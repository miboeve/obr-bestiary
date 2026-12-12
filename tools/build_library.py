#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把单文件怪物合集拆成 OBR Suite 的「托管 URL 库」结构。

    search/index.json                       总索引 { x: [...], m: { s: {...} } }
    data/bestiary/bestiary-<SOURCE>.json    按来源切分的怪物本体

插件读索引时要求：x[].c 是数字（1=怪物），x[].s 能解析成来源代码，
然后按 data/bestiary/bestiary-<SOURCE>.json 去取数据。所以：
  - 每条怪物的 source 必须等于文件名里的来源代码
  - x[].n 放英文名、x[].cn 放中文名（中文界面显示 cn || n）
  - x[].u 是 slug，用作行身份，同库内不能重复

用法：python tools/build_library.py
"""
import json
import os
import re
import unicodedata

# (来源代码, 单文件路径, 索引起始编号)
# 2026-12-01：奥迪尔 5 只（HOMEBREW）已按用户要求移出库，源文件挪到 archive/
# 2026-12-09：罗德岛外勤指南（ROH）已按用户要求移出库，源文件挪到 archive/
SOURCES = [
    ("DRAGONIX", "dragonix_monsters.json", 9002),
    ("MME1", "mme1_monsters.json", 9003),
    ("COTC", "cotc_monsters.json", 9101),
    ("TOH", "toh_monsters.json", 9102),
    ("CTH5E", "cth5e_monsters.json", 9103),
    ("IK", "ik_monsters.json", 9104),
]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def slugify(name: str) -> str:
    """与插件 src/utils/localContent.ts 的 slugify 保持一致。"""
    s = (name or "").lower()
    s = unicodedata.normalize("NFKD", s)
    s = re.sub(r"[\u0300-\u036f]", "", s)
    s = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", s)
    s = re.sub(r"^-+|-+$", "", s)
    return s[:80]


def main() -> None:
    os.makedirs(os.path.join(ROOT, "search"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "data", "bestiary"), exist_ok=True)

    entries, sources_map, next_id, seen_u = [], {}, 1, set()
    pending = []

    for code, filename, source_num in SOURCES:
        path = os.path.join(ROOT, filename)
        if not os.path.exists(path):
            print(f"跳过（缺文件）：{filename}")
            continue
        doc = json.load(open(path, encoding="utf-8"))
        monsters = doc["monster"]
        for m in monsters:
            m["source"] = code
            eng = str(m.get("ENG_name") or m.get("name") or "").strip()
            cn = str(m.get("name") or "").strip()
            u = slugify(eng or cn) or f"entry-{next_id}"
            base, n = u, 2
            while u in seen_u:
                u = f"{base}-{n}"
                n += 1
            seen_u.add(u)
            entries.append({"id": next_id, "c": 1, "n": eng, "cn": cn, "s": code, "u": u})
            next_id += 1
        sources_map[code] = source_num
        pending.append((code, filename, doc, monsters))
        print(f"{code}: {len(monsters)} 只 ← {filename}")

    index = {"x": entries, "m": {"s": sources_map}}
    with open(os.path.join(ROOT, "search", "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
        f.write("\n")

    for code, filename, doc, monsters in pending:
        out = os.path.join(ROOT, "data", "bestiary", f"bestiary-{code}.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump({"monster": monsters}, f, ensure_ascii=False, indent=2)
            f.write("\n")
        # 单文件版同步改写 source，保持与库一致
        with open(os.path.join(ROOT, filename), "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"  → data/bestiary/bestiary-{code}.json")

    print(f"\n索引 {len(entries)} 条，来源 {len(sources_map)} 个")


if __name__ == "__main__":
    main()
