"""Build the public directory using only the Python standard library."""

import argparse
import html
import json
import os
from pathlib import Path
import re
import shutil
from string import Template
import sys
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
LOGIN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
REPOSITORY_NAME = re.compile(r"[a-zA-Z0-9_.-]+")
TOPICS = {"software", "books", "languages"}


def read_organizations():
    organizations = json.loads((ROOT / "organizations.json").read_text(encoding="utf-8"))
    seen = set()
    for org in organizations:
        login = org["login"]
        if not LOGIN.fullmatch(login) or login in seen:
            raise ValueError(f"Invalid or duplicate organization login: {login}")
        if not org["topics"] or set(org["topics"]) - TOPICS:
            raise ValueError(f"Invalid topics for {login}")
        seen.add(login)
    return organizations


def fetch_public_repositories(login, token=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "root-enterprise-directory"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    repositories = {}
    page = 1
    while True:
        url = f"https://api.github.com/orgs/{login}/repos?type=public&per_page=100&page={page}"
        with urlopen(Request(url, headers=headers), timeout=10) as response:
            rows = json.load(response)
            has_next = 'rel="next"' in response.headers.get("Link", "")
        if not isinstance(rows, list):
            raise ValueError("GitHub did not return a repository list")

        for row in rows:
            name = row.get("name", "")
            owner = (row.get("owner") or {}).get("login", "")
            if (
                row.get("private") is False
                and row.get("visibility") == "public"
                and owner.lower() == login
                and REPOSITORY_NAME.fullmatch(name)
                and name not in {".", ".."}
            ):
                repositories[name.lower()] = {
                    "name": name,
                    "description": row.get("description") or "",
                    "archived": row.get("archived") is True,
                }
        if not has_next:
            return [repositories[key] for key in sorted(repositories)]
        page += 1


def repository_links(login, organization_name, repositories):
    directory_link = (
        f'<a href="https://github.com/orgs/{login}/repositories" '
        f'aria-label="{organization_name} repositories on GitHub">GitHub repositories '
        '<span aria-hidden="true">↗</span></a>'
    )
    if repositories is None:
        return directory_link
    if not repositories:
        return f'<span class="empty-repositories">0 public repositories</span>\n{directory_link}'

    links = []
    for repo in repositories:
        name = html.escape(repo["name"])
        description = html.escape(repo["description"])
        archived = '<span class="archived">Archived</span>' if repo["archived"] else ""
        text = f"<p>{description}</p>" if description else ""
        links.append(f'<li><a href="https://github.com/{login}/{name}">{name}</a>{archived}{text}</li>')

    count = len(links)
    noun = "repository" if count == 1 else "repositories"
    return (
        f"<details><summary>{count} public {noun}</summary>\n"
        + '<ul class="repository-list">\n'
        + "\n".join(links)
        + f'\n</ul><p class="github-directory">{directory_link}</p></details>'
    )


def organization_card(org, repositories):
    login = org["login"]
    name = html.escape(org["name"])
    mark = html.escape(org["mark"])
    color = html.escape(org["color"])
    topics = " ".join(org["topics"])
    description = html.escape(org["description"])
    return f'''          <article class="organization-card" data-topics="{topics}">
            <div class="organization-info">
              <div class="organization-name">
                <span class="organization-mark" data-color="{color}" aria-hidden="true">{mark}</span>
                <div>
                  <h3><a href="https://github.com/{login}">{name}</a></h3>
                  <p class="organization-login">@{login}</p>
                </div>
              </div>
              <p class="organization-description">{description}</p>
            </div>
            <div class="organization-actions">
              {repository_links(login, name, repositories)}
            </div>
          </article>'''


def build_site(include_repositories):
    cards = []
    token = os.environ.get("GITHUB_TOKEN")
    for org in read_organizations():
        repositories = None
        if include_repositories:
            login = org["login"]
            try:
                repositories = fetch_public_repositories(login, token)
                print(f"{login}: indexed {len(repositories)} public repositories")
            except (OSError, ValueError) as error:
                print(f"{login}: using the GitHub directory link ({error})", file=sys.stderr)
        cards.append(organization_card(org, repositories))

    template = Template((SITE / "index.html").read_text(encoding="utf-8"))
    page = template.substitute(organizations="\n".join(cards))
    output = ROOT / "build"
    output.mkdir(exist_ok=True)
    shutil.copytree(SITE / "assets", output / "assets", dirs_exist_ok=True)
    for asset in ("site.css", "directory.js"):
        shutil.copyfile(SITE / asset, output / asset)
    with TemporaryDirectory(dir=output) as temporary:
        pending = Path(temporary) / "index.html"
        pending.write_text(page, encoding="utf-8")
        pending.replace(output / "index.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-repositories", action="store_true", help="Fetch public repository listings from GitHub")
    build_site(parser.parse_args().public_repositories)
