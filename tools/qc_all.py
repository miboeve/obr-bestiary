#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全库质检：结构 / 数值 / 名称 / 文本规范 / 条目 / 骰子标签。
输出按类别汇总 + 样例，供人工判定哪些是错误。"""
import json
import os
import re
import glob
import collections

ROOT = r"C:/workbuddy/obr_monster"
BEST = os.path.join(ROOT, "data", "bestiary")
OUT = r"C:/workbuddy/_tmp/monster_obr/qc_all_report.txt"

CANON_TYPES = ["异怪", "野兽", "天族", "构装", "龙", "元素", "精类", "邪魔", "巨人",
               "类人", "怪物", "泥怪", "植物", "亡灵"]

# 繁体 / 非规范用字（用户排印规范：它们、信息、连接；不用牠/資訊/連結等）
BAD_CHARS = {
    "牠": "它们", "牠們": "它们", "妳": "你",
    "裡": "里", "說": "说", "這": "这", "個": "个", "來": "来",
    "時": "时", "會": "会", "為": "为", "與": "与", "對": "对", "開": "开",
    "關": "关", "們": "们", "麼": "么", "樣": "样", "種": "种", "點": "点",
    "還": "还", "進": "进", "過": "过", "動": "动", "現": "现", "實": "实",
    "應": "应", "該": "该", "無": "无", "數": "数", "間": "间", "體": "体",
    "發": "发", "現": "现", "傷": "伤", "擊": "击", "敵": "敌", "範": "范",
    "圍": "围", "離": "离", "選": "选", "擇": "择", "檢": "检",
    "資訊": "信息", "連結": "连接", "芝士": "奶酪",
}
# markdown / 结构残留
MD_RESIDUE = [r"\*\*", r"^\|", r"!\[", r"<br\s*/?>", r"&nbsp;", r"&amp;", r"`"]
# 重复标点
DUP_PUNCT = [r"。{2,}", r"，{2,}", r"；{2,}", r"、{2,}", r"：{2,}", r"！{2,}", r"\?{2,}"]

issues = collections.defaultdict(list)


def add(kind, code, name, detail):
    issues[kind].append((code, name, detail))


def text_of(m):
    """把怪物所有可读文本拼起来，用于文本规范检查。"""
    parts = [m.get("name", ""), m.get("ENG_name", "")]
    for k in ("trait", "action", "bonus", "reaction", "legendary"):
        for e in m.get(k, []) or []:
            parts.append(e.get("name", ""))
            parts.extend(x for x in (e.get("entries") or []) if isinstance(x, str))
    parts.extend(m.get("legendaryHeader") or [])
    parts.extend(m.get("languages") or [])
    parts.extend(m.get("senses") or [])
    for k in ("immune", "resist", "vulnerable", "conditionImmune"):
        parts.extend(m.get(k) or [])
    return "\n".join(p for p in parts if isinstance(p, str))


def check(code, m):
    name = m.get("name", "")
    # --- 结构 ---
    for k in ("ac", "hp", "speed", "cr"):
        if k not in m:
            add("缺字段", code, name, k)
    for k in ("str", "dex", "con", "int", "wis", "cha"):
        if k not in m:
            add("缺字段", code, name, k)

    # --- 名称 ---
    if not name.strip():
        add("名称空", code, name, "")
    if name.count("（") != name.count("）"):
        add("名称括号不配对", code, name, name)
    if len(name) > 40:
        add("名称过长", code, name, name)
    if re.search(r"[A-Za-z]{3,}", name) and m.get("ENG_name"):
        add("中文名含英文", code, name, name)
    if "  " in name:
        add("名称多空格", code, name, repr(name))

    # --- 数值 ---
    ac = m.get("ac")
    acv = None
    if isinstance(ac, list) and ac:
        acv = ac[0].get("ac") if isinstance(ac[0], dict) else ac[0]
    elif isinstance(ac, int):
        acv = ac
    if acv is not None and (acv < 1 or acv > 45):
        add("AC 异常", code, name, str(acv))
    hp = m.get("hp") or {}
    if "average" in hp and (hp["average"] <= 0 or hp["average"] > 2000):
        add("HP 异常", code, name, str(hp.get("average")))
    cr = m.get("cr")
    if cr not in (None, "—") and not re.match(r"^\d+(/\d+)?$", str(cr)):
        add("CR 非数字", code, name, str(cr))

    # --- 类型 ---
    t = m.get("type") or {}
    tt = t.get("type") if isinstance(t, dict) else t
    if not tt:
        add("类型空", code, name, "")
    elif tt not in CANON_TYPES:
        add("类型非标准", code, name, str(tt))

    # --- 条目 ---
    for k in ("trait", "action", "bonus", "reaction", "legendary"):
        seen = set()
        for e in m.get(k, []) or []:
            en = (e.get("name") or "").strip()
            if not en:
                add("条目名为空", code, name, k)
            elif len(en) > 30:
                add("条目名过长", code, name, f"{k}:{en[:40]}")
            elif en in seen:
                add("条目重名", code, name, f"{k}:{en}")
            seen.add(en)
            if not e.get("entries"):
                add("条目无正文", code, name, f"{k}:{en}")
            for x in e.get("entries") or []:
                if isinstance(x, str) and len(x) > 1200:
                    add("条目超长", code, name, f"{k}:{en} {len(x)}字")

            # 条目名里混入英文（应拆到 ENG_name）
            if en and re.search(r"[A-Za-z]{3,}", en):
                add("条目名含英文", code, name, f"{k}:{en}")

    # --- 名称字段 ---
    eng = m.get("ENG_name") or ""
    if eng and re.search(r"[\u4e00-\u9fff]", eng):
        add("英文名含中文", code, name, eng)
    if eng and eng.strip() == name.strip():
        add("中英名相同", code, name, eng)

    # --- 解析错位：条目正文里出现字段名 ---
    for k in ("trait", "action", "bonus", "reaction", "legendary"):
        for e in m.get(k, []) or []:
            for x in e.get("entries") or []:
                if isinstance(x, str) and re.search(r"(护甲等级|生命值|挑战等级|被动察觉|伤害免疫|状态免疫)", x):
                    add("正文混入字段", code, name, f"{k}:{e.get('name','')} → {x[:40]}")

    # --- 文本规范 ---
    txt = text_of(m)
    for bad, good in BAD_CHARS.items():
        if bad in txt:
            add("非规范用字", code, name, f"{bad}→{good}")
    for pat in MD_RESIDUE:
        if re.search(pat, txt, re.M):
            add("markdown残留", code, name, pat)
    for pat in DUP_PUNCT:
        if re.search(pat, txt):
            add("重复标点", code, name, pat)
    if "{@dc" in txt:
        add("dc标签", code, name, "{@dc 会吃掉 DC 字样")
    # 骰子标签
    if re.search(r"\{@hit\s*\}", txt):
        add("骰子标签", code, name, "{@hit} 无数字")
    if re.search(r"\{@damage\s*\}", txt):
        add("骰子标签", code, name, "{@damage} 空")
    if txt.count("{@") != txt.count("}"):
        add("骰子标签", code, name, "标签未闭合")
    # 中文括号配对
    if txt.count("（") != txt.count("）"):
        add("括号不配对", code, name, f"（{txt.count('（')} ）{txt.count('）')}")


def main():
    files = sorted(glob.glob(os.path.join(BEST, "bestiary-*.json")))
    total = 0
    for f in files:
        code = os.path.basename(f).replace("bestiary-", "").replace(".json", "")
        doc = json.load(open(f, encoding="utf-8"))
        for m in doc.get("monster", []):
            total += 1
            check(code, m)

    lines = [f"共检查 {total} 只", ""]
    for kind in sorted(issues, key=lambda k: -len(issues[k])):
        rows = issues[kind]
        codes = collections.Counter(c for c, _, _ in rows)
        lines.append(f"### {kind}: {len(rows)} 处  | " +
                     " ".join(f"{k}×{v}" for k, v in codes.most_common()))
        for c, n, d in rows[:12]:
            lines.append(f"    [{c}] {n} | {d}")
        if len(rows) > 12:
            lines.append(f"    …其余 {len(rows)-12} 处")
        lines.append("")
    open(OUT, "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines[:60]))
    print("\n完整报告:", OUT)


if __name__ == "__main__":
    main()
