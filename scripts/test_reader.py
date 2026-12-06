from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1] / "build"


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.word_links = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
            if "data-word" in attrs:
                self.word_links.append(attrs["href"])


class ReaderTests(unittest.TestCase):
    def test_the_home_and_six_reading_rooms_have_standalone_word_links(self):
        room_pages = list((ROOT / "rooms").glob("*/index.html"))
        self.assertEqual(len(room_pages), 6)
        for path in [ROOT / "index.html", *room_pages]:
            self.assertTrue(Document(path).word_links, path)

    def test_internal_links_resolve_with_scripts_disabled(self):
        paths = [ROOT / "index.html", *ROOT.glob("rooms/*/index.html"), ROOT / "dictionary/index.html"]
        docs = {path: Document(path) for path in paths}
        for path, doc in docs.items():
            for href in doc.links:
                url = urlsplit(href)
                if url.scheme or url.netloc:
                    continue
                target = (path.parent / url.path).resolve() if url.path else path
                self.assertTrue(target.is_file(), (path, href))
                if target in docs and url.fragment:
                    self.assertIn(url.fragment, docs[target].ids, (path, href))
