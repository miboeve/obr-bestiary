# Uldur / 奥迪尔 首领数据（OBR Monster Studio）

《艾泽拉斯勇士 5E 扩展规则书》自制首领的 5etools 风格怪物数据，单文件、可直接被
OBR Suite 的「URL 订阅（自动更新）」拉取。

## 文件

| 文件 | 内容 |
|---|---|
| `uldur_bosses.json` | 五只怪合订本（订阅用这一个文件） |

内含：

| 怪物 | CR | 英文名 |
|---|---|---|
| 戈霍恩，人造血神 | 15 | G'huun, the Artificial Blood God |
| 拆解者米斯拉克斯 | 14 | Mythrax the Unraveler |
| 黑暗幼体 | 7 | Dark Young |
| 喋喋不休的恐魔 | 5 | Gibbering Horror |
| 戈霍恩幼体 | 1/2 | Spawn of G'huun |

## 订阅地址

优先用 raw（更新最快，缓存 5 分钟）：

```
https://raw.githubusercontent.com/miboeve/obr-bestiary/main/uldur_bosses.json
```

国内直连 raw 不稳时换 jsDelivr 镜像：

```
https://cdn.jsdelivr.net/gh/miboeve/obr-bestiary@main/uldur_bosses.json
```

jsDelivr 分支引用有 12 小时 CDN 缓存 + 7 天浏览器缓存，改完内容要手动清一次：

```
https://purge.jsdelivr.net/gh/miboeve/obr-bestiary@main/uldur_bosses.json
```

浏览器打开返回 `"status": "finished"` 即生效。

## 更新流程

1. 改 `uldur_bosses.json`（可直接用 Monster Studio 编辑后导出覆盖）
2. `git add -A && git commit -m "update" && git push`
3. 用 jsDelivr 的话，再走一次上面的 purge 链接

订阅端每次会话启动会重新拉取；拉取失败会保留上次缓存的内容。

## 格式要点

- 顶层 `{ "monster": [ … ] }`，也兼容裸数组或单对象
- 特性/动作/附赠/反应/传奇五个分节都是 `{ "name": …, "entries": ["字符串"] }`
- 渲染器会把 `entries` 数组用空格拼成一整段，需要分段就拆成多条 entry
- 行内标签用 `{@hit 12}` / `{@damage 3d6}`，但 **DC 写纯文本**（`DC 18`）——
  这套渲染器会把 `{@dc 18}` 的「DC」吃掉
