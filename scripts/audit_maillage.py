#!/usr/bin/env python3
"""Audit editorial links in a Hugo production build. See reports/maillage/README.md."""
import argparse
import collections
import csv
import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
HOST = "www.arnaudlanglade.com"


def path_of(url):
    return unquote(urlsplit(url).path) or "/"


def lang_of(path):
    match = re.search(r"\.(en|fr)\.md$", path)
    return match.group(1) if match else ""


def front_tags(source, key):
    front = source.split("---", 2)[1] if source.startswith("---") else ""
    match = re.search(r"^" + key + r":\s*(\[[^\]]*\]|(?:\n[ \t]+- [^\n]+)+|[^\n]+)", front, re.M)
    if not match:
        return []
    value = match.group(1).strip()
    if value.startswith("["):
        return [v.strip().strip("'\042") for v in value[1:-1].split(",") if v.strip()]
    if value.startswith("-"):
        return [v.strip().strip("'\042") for v in re.findall(r"- ([^\n]+)", value)]
    return [value.strip("'\042")]


class Links(HTMLParser):
    void = set("area base br col embed hr img input link meta param source track wbr".split())

    def __init__(self, legacy_cards=True):
        super().__init__(convert_charrefs=True)
        self.legacy_cards = legacy_cards
        self.stack = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set(attrs.get("class", "").split())
        parent = self.stack[-1][1] if self.stack else (False, False, False)
        editorial = parent[0] or "data-editorial-content" in attrs or "content" in classes
        card = parent[1] or "data-editorial-card" in attrs
        automatic = parent[2] or "data-recommendations" in attrs
        if tag == "a" and attrs.get("href"):
            # Legacy page-link cards use these classes.
            legacy_card = "btn-primary" in classes and editorial
            self.links.append((attrs["href"], editorial, card or legacy_card, automatic or (self.legacy_cards and "card" in classes and not editorial)))
        if tag not in self.void:
            self.stack.append((tag, (editorial, card, automatic)))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.void:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--revision", help="Read source metadata from this Git revision")
    args = parser.parse_args()
    rows = list(csv.DictReader(subprocess.check_output(
        ["hugo", "list", "all"], cwd=ROOT, text=True).splitlines()))
    pages = {}
    aliases = collections.defaultdict(set)
    sources = {}
    for row in rows:
        src = row["path"]
        lang = lang_of(src)
        if row["kind"] != "page" or row["section"] not in ("blog", "talks") or not lang:
            continue
        url = path_of(row["permalink"])
        source = (subprocess.check_output(["git", "show", f"{args.revision}:{src}"], cwd=ROOT, text=True)
                  if args.revision else (ROOT / src).read_text())
        pages[url] = {"source": src, "language": lang, "type": row["section"],
                      "tags": front_tags(source, "tags"), "series": front_tags(source, "series")}
        sources[url] = source
        key = str(Path(src).parent.relative_to("content"))
        for alias in (key, key.split("/")[-1], url.strip("/"), url.strip("/").split("/")[-1]):
            aliases[alias.lower()].add(url)
    tag_urls = set()
    for file in args.public.rglob("index.html"):
        rel = "/" + file.parent.relative_to(args.public).as_posix().strip(".") + "/"
        if re.match(r"^/(fr/)?tags/[^/]+/$", rel):
            tag_urls.add(rel)
    for url in tag_urls:
        key = re.sub(r"^/(fr/)?", "", url).strip("/")
        aliases[key.lower()].add(url)
    incoming = collections.defaultdict(set)
    edges = []
    broken = []
    fallbacks = []
    recommendations = set()
    for url, page in sorted(pages.items()):
        file = args.public / url.strip("/") / "index.html"
        if not file.exists():
            broken.append({"source": url, "target": "missing rendered page"})
            continue
        html = Links()
        html.feed(file.read_text())
        for href, editorial, card, automatic in html.links:
            target = urlsplit(urljoin("https://" + HOST + url, href))
            if target.hostname not in (HOST, "arnaudlanglade.com"):
                continue
            dest = unquote(target.path)
            if automatic and dest in pages and dest != url:
                recommendations.add((url, dest))
            if not editorial or automatic:
                continue
            if dest == url:
                continue
            if dest not in pages and dest not in tag_urls:
                local = args.public / dest.lstrip("/")
                if not (local.is_file() or (local / "index.html").is_file()):
                    broken.append({"source": url, "target": dest})
                continue
            kind = "card" if card else "text"
            edge = (url, dest, kind)
            if edge not in edges:
                edges.append(edge)
                incoming[dest].add(url)
            if page["language"] == "fr" and (dest in pages and pages[dest]["language"] == "en" or dest in tag_urls and not dest.startswith("/fr/")):
                fallbacks.append({"source": url, "target": dest})
        for ref in re.findall(r'{{[<%]\s*(?:page-link|local-link)\s+page=["\x27]([^"\x27]+)', sources[url]):
            key = ref.strip("/").lower()
            if key not in aliases:
                broken.append({"source": url, "target": ref, "kind": "shortcode"})
    outgoing = collections.defaultdict(set)
    for src, dst, kind in edges:
        outgoing[src].add(dst)
    per_page = {}
    recommended = collections.defaultdict(list)
    for src, dst in sorted(recommendations):
        recommended[src].append(dst)
    for url, page in sorted(pages.items()):
        per_page[url] = {**page, "incoming": sorted(incoming[url]), "outgoing": sorted(outgoing[url]),
                         "recommendations": recommended[url]}
    summary = {}
    for lang in ("en", "fr"):
        group = [url for url, page in pages.items() if page["language"] == lang]
        summary[lang] = {
            "articles": sum(pages[u]["type"] == "blog" for u in group),
            "talks": sum(pages[u]["type"] == "talks" for u in group),
            "editorial_edges": sum(src in group for src, _, _ in edges),
            "text_edges": sum(src in group and kind == "text" for src, _, kind in edges),
            "card_edges": sum(src in group and kind == "card" for src, _, kind in edges),
            "isolated_no_incoming": sum(not incoming[u] for u in group),
            "isolated_no_outgoing": sum(not outgoing[u] for u in group),
            "isolated_both": sum(not incoming[u] and not outgoing[u] for u in group),
            "automatic_recommendations": sum(src in group for src, _ in recommendations),
            "tags": sum(u.startswith("/fr/") == (lang == "fr") for u in tag_urls),
        }
    tag_details = {}
    for url in sorted(tag_urls):
        slug = url.rstrip("/").split("/")[-1]
        lang = "fr" if url.startswith("/fr/") else "en"
        members = [u for u, p in pages.items() if p["language"] == lang and slug in [t.lower() for t in p["tags"]]]
        tag_details[url] = {"members": sorted(members), "editorial_incoming": sorted(incoming[url])}
    translations = collections.defaultdict(list)
    for url, page in pages.items():
        translations[str(Path(page["source"]).parent)].append(page["language"])
    untranslated = sorted(url for url, page in pages.items() if len(translations[str(Path(page["source"]).parent)]) == 1)
    result = {"summary": summary, "tags": tag_details, "without_translation": untranslated, "broken": sorted(broken, key=lambda x: (x["source"], x["target"])),
              "fallbacks": sorted(fallbacks, key=lambda x: (x["source"], x["target"])),
              "edges": sorted(edges), "recommendations": sorted(recommendations), "pages": per_page}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({**summary, "broken": len(broken), "fallbacks": len(fallbacks)}, indent=2))


if __name__ == "__main__":
    main()
