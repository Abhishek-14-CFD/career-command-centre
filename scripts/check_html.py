#!/usr/bin/env python3
"""Fail deployment when dashboard HTML has unbalanced tags or pages outside main."""
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}

class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errors, self.ids = [], [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            if a["id"] in self.ids:
                self.errors.append(f"duplicate id: {a['id']}")
            self.ids.add(a["id"])
        if tag == "section" and "page" in (a.get("class") or "").split() and "main" not in self.stack:
            self.errors.append(f"page '{a.get('id')}' is outside <main>")
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        line = self.getpos()[0]
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"line {line}: unexpected </{tag}>")
            return
        self.stack.pop()

check = Check()
check.feed(Path("index.html").read_text(encoding="utf-8"))
if check.stack:
    check.errors.append(f"unclosed tags: {check.stack}")
if check.errors:
    raise SystemExit("HTML structure check failed:\n" + "\n".join(check.errors[:10]))
print("HTML structure check passed.")
