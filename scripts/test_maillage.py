#!/usr/bin/env python3
"""Integration checks against a production Hugo build (HUGO_PUBLIC=...)."""
import json
import os
import re
import unittest
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from audit_maillage import ROOT, HOST, Links, front_tags

PUBLIC = Path(os.environ.get("HUGO_PUBLIC", ROOT / "public"))
REPORT = json.loads(Path(os.environ.get("HUGO_AUDIT", ROOT / "reports/maillage/after.json")).read_text())
PAGES = REPORT["pages"]


def html(url):
    return (PUBLIC / url.strip("/") / "index.html").read_text()


def links(url):
    parser = Links(legacy_cards=False)
    parser.feed(html(url))
    return [(urlsplit(urljoin("https://" + HOST + url, href)).path, editorial, card, auto)
            for href, editorial, card, auto in parser.links]


class MaillageTests(unittest.TestCase):
    def test_related_and_explicit_priority(self):
        by_source = {(str(Path(p["source"]).parent.relative_to("content")).lower(), p["language"]): url
                     for url, p in PAGES.items()}
        for url, page in PAGES.items():
            with self.subTest(url=url):
                related = [dst for dst, _, _, auto in links(url) if auto]
                self.assertLessEqual(len(related), 3)
                self.assertEqual(len(related), len(set(related)))
                self.assertNotIn(url, related)
                for dst in related:
                    self.assertEqual(PAGES[dst]["type"], "blog")
                    self.assertEqual(PAGES[dst]["language"], page["language"])
                source = (ROOT / page["source"]).read_text()
                explicit = []
                for ref in front_tags(source, "related_posts"):
                    dst = by_source.get((ref.strip("/").lower(), page["language"]))
                    if dst and dst != url and dst not in explicit and PAGES[dst]["type"] == "blog":
                        explicit.append(dst)
                self.assertEqual(related[:min(3, len(explicit))], explicit[:3])

    def test_series_and_reciprocal_links(self):
        pairs = [
            ("understanding-business-before-coding", "agile-tour-bordeaux-2024"),
            ("testing-strategy-delivery", "agile-tour-bordeaux-2023"),
            ("ddd-structure-codebase-teams", "touraine-tech-2025"),
            ("how-did-I-organize-my-last-symfony-project", "afup-day-2024"),
            ("how-did-I-organize-my-last-symfony-project", "forum-php-2018"),
        ]
        for lang in ("en", "fr"):
            for article, talk in pairs:
                def find(section, slug):
                    return next(url for url, p in PAGES.items()
                                if p["source"] == f"content/{section}/{slug}/index.{lang}.md")
                a, t = find("blog", article), find("talks", talk)
                with self.subTest(article=a, talk=t):
                    self.assertIn(t, [dst for dst, ed, _, _ in links(a) if ed])
                    if talk != "forum-php-2018":
                        self.assertIn(a, [dst for dst, ed, _, _ in links(t) if ed])
            series = [url for url, p in PAGES.items() if p["language"] == lang and p["series"]]
            self.assertGreaterEqual(len(series), 7)
            collection = ("/fr" if lang == "fr" else "") + "/tags/software-mindset-series/"
            for url in series:
                self.assertIn(url, [dst for dst, _, _, _ in links(collection)])

    def test_fallback_and_card_types(self):
        forum = html("/fr/conferences/forum-php-2018/")
        self.assertRegex(forum, r'href="/repository-design-pattern/" hreflang="en"[^<]*</a>\s*<small>\(Version anglaise\)</small>')
        solid = html("/fr/solid-single-responsibility-principle/")
        self.assertIn("Version anglaise", solid)
        for url, target in [
            ("/fr/ddd-structurer-codebase-equipes/", "/fr/conferences/touraine-tech-2025/"),
            ("/fr/command-bus-design-pattern/", "/fr/tags/command-bus/"),
        ]:
            self.assertRegex(html(url), r'data-editorial-card[^>]*>\s*<a[^>]*href="' + re.escape(target) + r'"[\s\S]*?<img')

    def test_no_broken_editorial_references(self):
        self.assertEqual(REPORT["broken"], [])


if __name__ == "__main__":
    unittest.main()
