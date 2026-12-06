"""Build the linked reader from the Human Says Nonsense graph export."""

import argparse
from html import escape
import json
from pathlib import Path
import re
import shutil

from build import build_site

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "reader"
ROOMS = ("hsn", "shn", "nhs", "hns", "nsh", "snh")
TITLE = "Super Human Nonsense"
EDITIONS = {
    "hsn": "Human Says Nonsense",
    "shn": "Standard Human Nature",
    "nhs": "New Human School",
    "hns": "Human Nature Slang",
    "nsh": "NSHhнη",
    "snh": "Seneh · Nahas · Hasen",
}


def anchor(word):
    return "word-" + word.encode("utf-8").hex()


def script_data(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


class Reader:
    def __init__(self, graph, output):
        self.terms = graph["terms"]
        self.audiences = {key: set(words) for key, words in graph["audiences"].items()}
        self.imports = graph["imports"]
        self.readings = graph["readings"]
        self.output = output
        self.content = json.loads((ASSETS / "rooms.json").read_text(encoding="utf-8"))

    def link(self, word, prefix, label=None):
        if word not in self.terms:
            raise ValueError(f"unknown dictionary word {word!r}")
        display = self.terms[word]["label"] if label is None else label
        return (
            f'<a class="word" data-word="{escape(word)}" '
            f'href="{prefix}dictionary/index.html#{anchor(word)}">{escape(display)}</a>'
        )

    def prose(self, source, prefix="", room=None):
        parts = []
        for token in re.findall(r"\s+|\S+", source):
            if token.isspace():
                parts.append(token)
                continue
            before = token[:len(token) - len(token.lstrip("([{“‘\""))]
            stem = token[len(before):]
            tail = stem.rstrip(".,;:!?)]}”’\"")
            after = stem[len(tail):]
            if not tail:
                parts.append(escape(token))
                continue
            surface, sep, target = tail.partition("=")
            word = target if sep else surface.casefold()
            if room and word not in self.audiences[room]:
                raise ValueError(f"{room} does not contain {word!r} in {source!r}")
            parts.append(escape(before) + self.link(word, prefix, surface) + escape(after))
        return "".join(parts)

    def canonical(self, ids, prefix):
        parts = []
        for word in ids:
            label = self.terms[word]["label"]
            if parts and label not in {".", ",", ";", ":", "?", "!"}:
                parts.append(" ")
            parts.append(self.link(word, prefix))
        return "".join(parts)

    def paragraphs(self, lines, prefix="", room=None):
        return "".join(f"<p>{self.prose(line, prefix, room)}</p>" for line in lines)

    def page(self, title, content, prefix="", room=""):
        dictionary = f'{prefix}dictionary/index.html'
        return f"""<!doctype html>
<html lang="en" data-room="{room}" data-dictionary="{dictionary}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<link rel="stylesheet" href="{prefix}reader.css">
<script src="{prefix}lexicon.js" defer></script>
<script src="{prefix}reader.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to reading</a>
<header class="mast frame">
  <a class="brand" href="{prefix}index.html">{TITLE}</a>
  <nav aria-label="Site navigation"><a href="{prefix}index.html#rooms">Reading rooms</a><a href="{dictionary}">Dictionary</a></nav>
</header>
<main id="main" class="frame">{content}</main>
<footer class="foot frame">
  <a href="{prefix}index.html">{TITLE}</a>
  <a href="{prefix}directory/index.html">Root Enterprise directory</a>
</footer>
<aside class="inspector" id="inspector" aria-label="Word lookup" hidden>
  <div class="inspector-top">
    <button type="button" id="word-back">Back</button>
    <button type="button" id="word-close">Close</button>
  </div>
  <div id="word-details" role="region" aria-live="polite"></div>
  <a id="word-record" href="{dictionary}">Open dictionary entry</a>
</aside>
</body>
</html>
"""

    def homepage(self):
        landing = self.content["landing"]
        room_content = self.content["rooms"]
        room_cards = []
        for room in ROOMS:
            profile = room_content[room]
            room_cards.append(f"""
<article class="room-card" data-accent="{room}">
  <a class="room-name" href="rooms/{room}/index.html">{escape(profile["label"])}</a>
  <p>{self.prose(profile["summary"])}</p>
</article>""")
        main = f"""
<section class="hero">
  <div class="hero-main">
    <h1>{self.prose(landing["heading"])}</h1>
    <div class="prose">{self.paragraphs(landing["intro"])}</div>
    <a class="primary" href="#rooms">Choose a reading room</a>
  </div>
  <aside class="specimen">
    <h2>Try a word</h2>
    <p>{self.prose(landing["demo"])}</p>
  </aside>
</section>
<section class="room-index" id="rooms">
  <h2>{self.prose(landing["questions"])}</h2>
  <div class="room-grid">{"".join(room_cards)}</div>
  <p class="leave">{self.prose(landing["after"])}</p>
</section>"""
        return self.page(TITLE, main)

    def room_page(self, room):
        prefix = "../../"
        profile = self.content["rooms"][room]
        sections = []
        for section in profile["sections"]:
            heading = self.prose(section["heading"], prefix, room)
            paragraphs = self.paragraphs(section["paragraphs"], prefix, room)
            sections.append(f'<section class="lesson"><h2>{heading}</h2>{paragraphs}</section>')
        chapters = "".join(
            f'<section class="lesson"><h3>{escape(chapter["title"])}</h3>'
            + "".join(f"<p>{self.canonical(line, prefix)}</p>" for line in chapter["lines"])
            + "</section>"
            for chapter in self.readings[room]
        )
        label = escape(profile["label"])
        nav = "".join(
            f'<a href="../{item}/index.html">{escape(self.content["rooms"][item]["label"])}</a>'
            for item in ROOMS if item != room
        )
        main = f"""
<header class="room-intro" data-accent="{room}">
  <div><a class="context" href="{prefix}index.html#rooms">{label}</a>
  <h1>{self.prose(profile["heading"], prefix, room)}</h1></div>
  <p class="room-example">{self.prose(profile["example"], prefix, room)}</p>
</header>
<article class="lessons">{"".join(sections)}</article>
<details class="reading">
  <summary>Read {escape(EDITIONS[room])}</summary>
  {chapters}
</details>
<nav class="rooms-nav" aria-label="Other reading rooms">{nav}</nav>"""
        return self.page(f'{profile["label"]} · {TITLE}', main, prefix, room)

    def dictionary(self):
        prefix = "../"
        entries = []
        for word, entry in sorted(self.terms.items(), key=lambda pair: (pair[1]["label"].casefold(), pair[0])):
            label = escape(entry["label"])
            rows = self.definition_rows(entry, prefix)
            scopes = " ".join(key for key in ROOMS if word in self.audiences[key])
            search = escape((entry["label"] + " " + word).casefold())
            entries.append(
                f'<article class="entry" id="{anchor(word)}" data-scopes="{scopes}" data-search="{search}">'
                f'<h2>{label}</h2><div>{rows}</div></article>'
            )
        options = "".join(
            f'<option value="{key}">{escape(self.content["rooms"][key]["label"])}</option>' for key in ROOMS
        )
        main = f"""
<header class="dictionary-head">
  <h1>Dictionary</h1>
  <div class="filters" hidden>
    <label>Find a word <input id="search-word" type="search" autocomplete="off"></label>
    <label>Reading room <select id="search-room"><option value="">All rooms</option>{options}</select></label>
  </div>
  <p id="search-state" aria-live="polite" hidden></p>
</header>
<div class="entries">{"".join(entries)}</div>"""
        return self.page(f"Dictionary · {TITLE}", main, prefix)

    def definition_rows(self, entry, prefix):
        rows = []
        for definition in entry["definitions"]:
            tag = definition.get("scope")
            scope = f'<span class="scope">@ {escape(tag)}</span>' if tag else ""
            group = definition.get("group") or ""
            text = self.canonical(definition["body"], prefix) or "Starting mark"
            context = f' data-group="{escape(group)}"' if tag else ""
            rows.append(f'<p class="definition"{context}>{text} {scope}</p>')
        return "".join(rows)

    def build(self, include_repositories):
        pages = {"index.html": self.homepage(), "dictionary/index.html": self.dictionary()}
        for room in ROOMS:
            pages[f"rooms/{room}/index.html"] = self.room_page(room)
        for rel, page in pages.items():
            path = self.output / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(page, encoding="utf-8")
        (self.output / "lexicon.js").write_text(
            "window.lexicon = " + script_data({
                word: {
                    "key": anchor(word), "label": term["label"], "definitions": term["definitions"],
                    "rooms": [room for room in ROOMS if word in self.audiences[room]],
                }
                for word, term in self.terms.items()
            }) + ";\nwindow.lexiconImports = " + script_data(self.imports) + ";\n",
            encoding="utf-8",
        )
        shutil.copyfile(ASSETS / "reader.css", self.output / "reader.css")
        shutil.copyfile(ASSETS / "reader.js", self.output / "reader.js")
        shutil.copytree(ROOT / "site/assets/fonts", self.output / "fonts", dirs_exist_ok=True)
        build_site(include_repositories, self.output / "directory")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", type=Path, default=ROOT / "etc/graph.json")
    parser.add_argument("--output", type=Path, default=ROOT / "build")
    parser.add_argument("--public-repositories", action="store_true")
    args = parser.parse_args()
    try:
        graph = json.loads(args.graph.read_text(encoding="utf-8"))
        Reader(graph, args.output).build(args.public_repositories)
    except FileNotFoundError as error:
        parser.exit(1, f"{error}\nRefresh the shared graph with make sync in Alpha Omega.\n")
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, f"Cannot build the reader: {error}\n")
