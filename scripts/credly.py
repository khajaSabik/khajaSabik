#!/usr/bin/env python3
"""Write public Credly certification badges into README.md between the CREDLY markers.
Stdlib only, no auth needed."""

import json
import re
import urllib.request
from datetime import date

USER = "khaja-sabik-ahmed"
SIZE = 110
README = "README.md"
START, END = "<!-- CREDLY:START -->", "<!-- CREDLY:END -->"


def fetch():
    badges, url = [], f"https://www.credly.com/users/{USER}/badges.json"
    while url:
        req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            page = json.load(r)
        badges += page["data"]
        url = page.get("metadata", {}).get("next_page_url")
    return badges


def render(badges):
    certs = [b for b in badges if b["badge_template"].get("type_category") == "Certification"]
    certs.sort(key=lambda b: b["issued_at_date"], reverse=True)
    lines = []
    for b in certs:
        name = b["badge_template"]["name"].replace("–", "-")
        img = b.get("image_url") or b["badge_template"]["image_url"]
        img = img.replace("images.credly.com/images/", f"images.credly.com/size/{SIZE}x{SIZE}/images/")
        lines.append(
            f'<a href="https://www.credly.com/badges/{b["id"]}" title="{name}">'
            f'<img src="{img}" alt="{name}" width="{SIZE}" height="{SIZE}"></a>'
        )
    footer = (f"\n\n<sub>{len(certs)} badge(s) · synced weekly from Credly · updated {date.today()} · "
              f'<a href="https://www.credly.com/users/{USER}/badges">verify on Credly</a></sub>')
    return f"{START}\n" + "\n".join(lines) + footer + f"\n{END}"


text = open(README, encoding="utf-8").read()
new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: render(fetch()), text, flags=re.S)
if new != text:
    open(README, "w", encoding="utf-8").write(new)
    print("README updated")
else:
    print("no changes")
