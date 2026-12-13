# 怪物库（OBR Suite 托管库）

两本第三方怪物书的 5etools 风格数据，按 OBR Suite 的「托管 URL 库」结构组织，
可被插件直接当远程库加载。

## 目录结构

```
search/index.json                              总索引（x 条目 + m.s 来源映射）
data/bestiary/bestiary-DRAGONIX.json           《致命住民图鉴》第一卷（318 只）
data/bestiary/bestiary-MME1.json               《怪物图鉴扩展 I》5.5e（496 只）
data/bestiary/bestiary-COTC.json               《历史秘闻：新月之城》生物图鉴（102 只）
data/bestiary/bestiary-TOH.json                《恐怖典籍》Tome of Horrors 2020（276 只）
data/bestiary/bestiary-CTH5E.json              克苏鲁神话 5e · 神话怪物（102 只）
data/bestiary/bestiary-IK.json                 钢铁国度怪物秘典（251 只）
dragonix_ / mme1_ / cotc_ / toh_ / cth5e_monsters.json   单文件合集
tools/build_library.py                         重新生成索引与数据文件
tools/render_index.mjs                         生成离线全量查询页（../怪物图鉴-全量查询.html）
tools/vendor/                                  statblock.js / i18n.js / style.css（与插件同源渲染器）
archive/uldur_bosses.json                      奥迪尔首领 5 只（已移出库，仅留底）
archive/roh_monsters.json                      罗德岛外勤指南 303 只（已移出库，仅留底）
img/tokens/<SOURCE>/<slug>.webp                68 只怪物的 token 立绘（256×256）
```

内含 **1545 只**，六个来源：

| 来源代码 | 内容 | 数量 |
|---|---|---|
| `DRAGONIX` | 《德拉戈尼克斯致命住民图鉴》第一卷（5e） | 318 |
| `MME1` | 《怪物图鉴扩展 I》5.5e | 496 |
| `COTC` | 《历史秘闻：新月之城》生物图鉴 | 102 |
| `TOH` | 《恐怖典籍》Tome of Horrors 2020 | 276 |
| `CTH5E` | 克苏鲁神话 5e · 神话怪物图鉴 + 克苏鲁团的怪物 | 102 |
| `IK` | 钢铁国度怪物秘典（Monsternomicon + 失落篇章） | 251 |

## 离线查询页

`怪物图鉴-全量查询.html` —— 单文件、双击即开、不联网也能用。内嵌全部怪物数据与插件同源渲染器，
支持中文名/英文名/类型/子标签搜索（空格分隔多条件）、按来源勾选、**按生物类型分类**
（归一为 5e 的 14 类 + 物件：异怪/野兽/天族/构装/龙/元素/精类/邪魔/巨人/类人/怪物/泥怪/植物/亡灵）、
按 CR 区间筛选，列表分页加载。

数据更新后重新生成：

```bash
node tools/render_index.mjs
```

## 接入方式

**方式一：添加库（推荐，全员共享、可在怪物图鉴里搜到）**

填入库根地址，**不带末尾斜杠**：

```
https://raw.githubusercontent.com/miboeve/obr-bestiary/main
```

国内直连 raw 不稳时换镜像：

```
https://cdn.jsdelivr.net/gh/miboeve/obr-bestiary@main
```

插件会自己读 `search/index.json`，再按来源去拉 `data/bestiary/bestiary-DRAGONIX.json`。
`data/bestiary/index.json` 那个映射文件不需要。

**方式二：URL 订阅（单文件，只进本地内容）**

```
https://raw.githubusercontent.com/miboeve/obr-bestiary/main/mme1_monsters.json
```

## 更新流程

1. 用 Monster Studio 编辑后导出，覆盖对应的单文件（`dragonix_monsters.json` / `mme1_monsters.json`）
2. 重新生成库结构：

   ```bash
   python tools/build_library.py
   ```

3. 提交推送：

   ```bash
   git add -A && git commit -m "update" && git push
   ```

4. 用 jsDelivr 镜像的话再清一次缓存（浏览器打开即可）：

   ```
   https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/search/index.json
   https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/data/bestiary/bestiary-DRAGONIX.json
   https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/data/bestiary/bestiary-MME1.json
   https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/data/bestiary/bestiary-COTC.json
   https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/data/bestiary/bestiary-TOH.json
   https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/data/bestiary/bestiary-CTH5E.json
   https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/data/bestiary/bestiary-IK.json
   ```

## 格式要点（写错了插件就不认）

- 索引必须是 `{ "x": [...], "m": { "s": { "DRAGONIX": 9002, "MME1": 9003, "COTC": 9101, "TOH": 9102, "CTH5E": 9103, "IK": 9104 } } }`
- `x[].c` **必须是数字**（1=怪物 / 2=法术 / 3=背景 / 4=物品 / 7=专长 / 10=种族），
  写成 `"c":"monster"` 会让详情面板显示 `?monster`
- `x[].s` 是来源代码，决定去拉哪个 `bestiary-<SOURCE>.json`；
  数据文件里每条怪物的 `source` 必须与文件名里的来源一致
- `x[].n` 英文名、`x[].cn` 中文名（中文界面显示 `cn || n`）、`x[].u` 是 slug 且不能重复
- 数据文件顶层只有一个 `{ "monster": [...] }`
- 渲染器会把 `entries` 数组用空格拼成一整段，需要分段就拆成多条 entry
- 行内标签用 `{@hit 12}` / `{@damage 3d6}`，但 **DC 写纯文本**（`DC 18`）——
  这套渲染器会把 `{@dc 18}` 的「DC」吃掉
- token 图用 `"tokenHref": { "type": "external", "url": "…" }` 绑定；
  缺这个字段时插件用统一的灰占位图（`monster-placeholder.svg`）
