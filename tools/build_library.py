#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 uldur_bosses.json（单文件合集）拆成 OBR Suite 的「托管 URL 库」结构：

    search/index.json                     总索引 { x: [...], m: { s: {...} } }
    data/bestiary/bestiary-HOMEBREW.json  怪物本体 { monster: [...] }

插件读索引时要求：x[].c 是数字（1=怪物），x[].s 能解析成来源代码，
然后按 data/bestiary/bestiary-<SOURCE>.json 去取数据。所以：
  - 每条怪物 source 必须改成 HOMEBREW（与文件名一致）
  - x[].n 放英文名、x[].cn 放中文名（中文界面显示 cn || n）
  - x[].u 是 slug，用作行身份，同一来源内不能重复
"""
import json
import os
import re
import unicodedata

SOURCE = "HOMEBREW"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "uldur_bosses.json")


def slugify(name: str) -> str:
    """与插件 src/utils/localContent.ts 的 slugify 保持一致。"""
    s = (name or "").lower()
    s = unicodedata.normalize("NFKD", s)
    s = re.sub(r"[\u0300-\u036f]", "", s)
    s = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", s)
    s = re.sub(r"^-+|-+$", "", s)
    return s[:80]


def main() -> None:
    doc = json.load(open(SRC, encoding="utf-8"))
    monsters = doc["monster"]

    entries = []
    seen = set()
    for i, m in enumerate(monsters, start=1):
        m["source"] = SOURCE
        eng = str(m.get("ENG_name") or m.get("name") or "").strip()
        cn = str(m.get("name") or "").strip()
        u = slugify(eng or cn) or f"monster-{i}"
        base, n = u, 2
        while u in seen:  # slug 撞车时加后缀，避免行身份重复
            u = f"{base}-{n}"
            n += 1
        seen.add(u)
        entries.append({"id": i, "c": 1, "n": eng, "cn": cn, "s": SOURCE, "u": u})

    index = {"x": entries, "m": {"s": {SOURCE: 9001}}}

    os.makedirs(os.path.join(ROOT, "search"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "data", "bestiary"), exist_ok=True)

    with open(os.path.join(ROOT, "search", "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
        f.write("\n")

    with open(os.path.join(ROOT, "data", "bestiary", f"bestiary-{SOURCE}.json"), "w", encoding="utf-8") as f:
        json.dump({"monster": monsters}, f, ensure_ascii=False, indent=2)
        f.write("\n")

    # 单文件订阅版同步改写 source，保持两份内容一致
    with open(SRC, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"索引 {len(entries)} 条 → search/index.json")
    print(f"怪物 {len(monsters)} 只 → data/bestiary/bestiary-{SOURCE}.json")
    for e in entries:
        print(f"  [{e['id']}] {e['cn']} / {e['n']}  u={e['u']}")


if __name__ == "__main__":
    main()
