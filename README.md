# Uldur 首领数据（OBR Suite 托管库）

《艾泽拉斯勇士 5E 扩展规则书》自制首领的 5etools 风格怪物数据，按 OBR Suite 的
「托管 URL 库」结构组织，可被插件直接当远程库加载。

## 目录结构

```
search/index.json                              总索引（x 条目 + m.s 来源映射）
data/bestiary/bestiary-HOMEBREW.json           奥迪尔首领（5 只）
data/bestiary/bestiary-DRAGONIX.json           Dragonix 致命住民图鉴（318 只）
uldur_bosses.json                              奥迪尔首领的单文件合集
dragonix_monsters.json                         Dragonix 图鉴的单文件合集
tools/build_library.py                         从两份单文件重新生成索引与数据文件
```

内含 **323 只**，两个来源：

| 来源代码 | 内容 | 数量 |
|---|---|---|
| `HOMEBREW` | 戈霍恩 / 米斯拉克斯 / 黑暗幼体 / 恐魔 / 幼体 | 5 |
| `DRAGONIX` | 《德拉戈尼克斯致命住民图鉴》第一卷全量 | 318 |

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

插件会自己读 `search/index.json`，再按来源去拉 `data/bestiary/bestiary-HOMEBREW.json`。
`data/bestiary/index.json` 那个映射文件不需要。

**方式二：URL 订阅（单文件，只进本地内容）**

```
https://raw.githubusercontent.com/miboeve/obr-bestiary/main/uldur_bosses.json
```

## 更新流程

1. 用 Monster Studio 编辑后导出，覆盖 `uldur_bosses.json`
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
   https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/data/bestiary/bestiary-HOMEBREW.json
   https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/data/bestiary/bestiary-DRAGONIX.json
   ```

## 格式要点（写错了插件就不认）

- 索引必须是 `{ "x": [...], "m": { "s": { "HOMEBREW": 9001 } } }`
- `x[].c` **必须是数字**（1=怪物 / 2=法术 / 3=背景 / 4=物品 / 7=专长 / 10=种族），
  写成 `"c":"monster"` 会让详情面板显示 `?monster`
- `x[].s` 是来源代码，决定去拉哪个 `bestiary-<SOURCE>.json`；
  数据文件里每条怪物的 `source` 必须与文件名里的来源一致
- `x[].n` 英文名、`x[].cn` 中文名（中文界面显示 `cn || n`）、`x[].u` 是 slug 且不能重复
- 数据文件顶层只有一个 `{ "monster": [...] }`
- 渲染器会把 `entries` 数组用空格拼成一整段，需要分段就拆成多条 entry
- 行内标签用 `{@hit 12}` / `{@damage 3d6}`，但 **DC 写纯文本**（`DC 18`）——
  这套渲染器会把 `{@dc 18}` 的「DC」吃掉
