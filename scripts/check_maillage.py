#!/usr/bin/env python3
"""Check internal links and related cards in a Hugo build."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from audit_maillage import Links, HOST


class Document(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.hrefs.append(attrs["href"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", type=Path, required=True)
    args = parser.parse_args()
    docs = {}
    for file in args.public.rglob("*.html"):
        url = "/" + file.relative_to(args.public).as_posix()
        if url.endswith("/index.html"):
            url = url[:-len("index.html")]
        doc = Document()
        doc.feed(file.read_text())
        docs[url] = doc
    errors = set()
    links = 0
    for url, doc in docs.items():
        for href in doc.hrefs:
            dest = urlsplit(urljoin("https://" + HOST + url, href))
            if dest.hostname not in (HOST, "arnaudlanglade.com"):
                continue
            links += 1
            path = unquote(dest.path)
            file = args.public / path.lstrip("/")
            target = path if path in docs else path.rstrip("/") + "/"
            if target not in docs and not file.is_file():
                errors.add(f"{url} -> {href} (missing)")
            elif dest.fragment and target in docs and unquote(dest.fragment) not in docs[target].ids:
                errors.add(f"{url} -> {href} (missing fragment)")
    cards = 0
    for url, doc in docs.items():
        if not (args.public / url.strip("/") / "index.html").is_file():
            continue
        page = Links(legacy_cards=False)
        page.feed((args.public / url.strip("/") / "index.html").read_text())
        related = [unquote(urlsplit(urljoin("https://" + HOST + url, href)).path)
                   for href, _, _, automatic in page.links if automatic]
        if len(related) > 3 or len(set(related)) != len(related) or url in related:
            errors.add(f"{url}: invalid recommendations {related}")
        for target in related:
            if target.startswith("/fr/") != url.startswith("/fr/"):
                errors.add(f"{url}: recommendation in another language: {target}")
        cards += len(related)
    for error in sorted(errors):
        print(error)
    print(f"{len(docs)} HTML files, {links} internal links, {cards} recommendations, {len(errors)} errors")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
