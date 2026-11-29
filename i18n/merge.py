#!/usr/bin/env python3
"""Merges i18n/src/<lang>-*.json into i18n/<lang>.json (sorted, validated)."""
import json, glob, os
here = os.path.dirname(os.path.abspath(__file__))
for code in ("kn", "hi"):
    merged = {}
    for f in sorted(glob.glob(os.path.join(here, "src", f"{code}-*.json"))):
        merged.update(json.load(open(f, encoding="utf-8")))
    with open(os.path.join(here, f"{code}.json"), "w", encoding="utf-8") as out:
        json.dump(dict(sorted(merged.items())), out, ensure_ascii=False, indent=1)
    print(code, len(merged), "strings")
