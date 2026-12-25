"""Checks entries.json before publishing. Usage: python3 check.py [previous-entries.json]"""
import json, re, sys
from datetime import date

def main():
    d = json.load(open("entries.json", encoding="utf-8")); bad = []
    def need(o, keys, where):
        for k in keys:
            if not o.get(k): bad.append(f"{where}: missing {k}")
    def when(s, where):
        try: date.fromisoformat(s)
        except (TypeError, ValueError): bad.append(f"{where}: bad date {s!r}")
    def links(a, where):
        if not a: bad.append(f"{where}: no sources")
        urls = [s.get("url", "") for s in a or []]
        if len(urls) != len(set(urls)): bad.append(f"{where}: repeated link")
        for s in a or []:
            if not s.get("name") or not re.match(r"https://[^\s\"<>]+$", s.get("url", "")): bad.append(f"{where}: bad link {s}")
    need(d, ["updated", "lead", "chart", "finds", "impacts", "models"], "page"); when(d.get("updated"), "page")
    need(d["lead"], ["title", "body"], "lead"); links(d["chart"].get("sources"), "chart")
    ids, titles = set(), set()
    for f in d["finds"]:
        w = "find " + str(f.get("id"))
        need(f, ["id", "added", "status", "title", "number", "numberLabel", "what", "catch", "future", "who"], w)
        if f.get("status") not in ("Tested", "Mixed", "Claim"): bad.append(f"{w}: bad label")
        if f.get("id") in ids or f.get("title") in titles: bad.append(f"{w}: duplicate")
        ids.add(f.get("id")); titles.add(f.get("title")); when(f.get("added"), w); links(f.get("sources"), w)
    for i in d["impacts"]:
        w = "outlook " + str(i.get("id")); need(i, ["id", "title", "outlook", "watch", "log"], w)
        for l in i.get("log", []): when(l.get("date"), w); need(l, ["note"], w)
    for m in d["models"]: need(m, ["when", "name", "maker", "note"], "model"); links(m.get("sources"), "model " + str(m.get("name")))
    if len(sys.argv) > 1:
        old = json.load(open(sys.argv[1], encoding="utf-8"))
        n = len(ids - {f["id"] for f in old["finds"]})
        if n > 5: bad.append(f"{n} new finds, the limit is 5")
        now = {i["id"]: i["log"] for i in d["impacts"]}
        for i in old["impacts"]:
            for l in i["log"]:
                if l not in now.get(i["id"], []): bad.append(f"outlook {i['id']}: old log line removed")
    print("\n".join(bad) or f"OK: {len(d['finds'])} finds, {len(d['models'])} models"); return bool(bad)

if __name__ == "__main__": sys.exit(main())
