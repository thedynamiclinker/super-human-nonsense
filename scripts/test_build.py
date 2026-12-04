import io
import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import build


def repository(name, *, visibility="public", private=False, owner="sample-org", description=None):
    return {
        "name": name,
        "visibility": visibility,
        "private": private,
        "owner": {"login": owner},
        "description": description,
    }


def response(rows, link=""):
    stream = io.BytesIO(json.dumps(rows).encode("utf-8"))
    stream.headers = {"Link": link}
    return stream


class PublicDirectoryTests(unittest.TestCase):
    @patch("build.urlopen")
    def test_only_public_repositories_from_the_organization_are_rendered(self, urlopen):
        urlopen.side_effect = [
            response(
                [
                    repository("zebra"),
                    repository("outside-org", owner="another-org"),
                    repository("private-repo", private=True),
                    repository("internal-repo", visibility="internal"),
                    repository(".."),
                ],
                '<https://api.github.com/orgs/sample-org/repos?page=2>; rel="next"',
            ),
            response([repository("alpha", description='<script>alert("test")</script>')]),
        ]

        repos = build.fetch_public_repositories("sample-org")
        page_queries = [parse_qs(urlparse(call.args[0].full_url).query) for call in urlopen.call_args_list]
        self.assertEqual([query["type"] for query in page_queries], [["public"], ["public"]])
        self.assertEqual([query["page"] for query in page_queries], [["1"], ["2"]])
        self.assertEqual([repo["name"] for repo in repos], ["alpha", "zebra"])

        markup = build.repository_links("sample-org", "Sample Org", repos)
        self.assertIn("https://github.com/sample-org/alpha", markup)
        self.assertIn("&lt;script&gt;", markup)
        self.assertNotIn("<script>", markup)

    def test_organization_link_works_without_a_snapshot(self):
        org = build.read_organizations()[0]
        markup = build.organization_card(org, None)
        self.assertIn(f'https://github.com/orgs/{org["login"]}/repositories', markup)
        self.assertNotIn("0 public repositories", markup)
