// 生成「全量怪物查询」单文件 HTML：内嵌数据 + 插件同源渲染器 + 按需渲染。
// 用法：node tools/render_index.mjs [输出路径]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "..");
const OUT = process.argv[2] || path.resolve(ROOT, "..", "怪物库-全量查询.html");

const SOURCE_LABEL = {
  DRAGONIX: "致命住民图鉴",
  MME1: "怪物图鉴扩展 I",
  COTC: "历史秘闻·新月之城",
  TOH: "恐怖典籍 2020",
  CTH5E: "克苏鲁神话 5e",
  IK: "钢铁国度秘典",
};

// ---- 数据 ----
const dir = path.join(ROOT, "data", "bestiary");
const all = [];
for (const f of fs.readdirSync(dir).filter((f) => /^bestiary-.*\.json$/.test(f))) {
  const code = f.replace(/^bestiary-|\.json$/g, "");
  const doc = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
  for (const m of doc.monster || []) {
    const { tokenHref, ...rest } = m;          // 查询页不加载 token 图
    rest.source = rest.source || code;
    all.push(rest);
  }
}
all.sort((a, b) => (a.name || "").localeCompare(b.name || "", "zh"));
const counts = {};
for (const m of all) counts[m.source] = (counts[m.source] || 0) + 1;

// ---- 渲染器：i18n + statblock 去模块化拼成普通脚本 ----
const i18nSrc = fs
  .readFileSync(path.join(HERE, "vendor", "i18n.js"), "utf8")
  .replace(/^export\s+/gm, "");
const sbSrc = fs
  .readFileSync(path.join(HERE, "vendor", "statblock.js"), "utf8")
  .replace(/^import\s+.*?;\s*$/gm, "")
  .replace(/^export\s+/gm, "");
const css = fs.readFileSync(path.join(HERE, "vendor", "style.css"), "utf8");

const chips = Object.entries(counts)
  .sort((a, b) => b[1] - a[1])
  .map(
    ([code, n]) =>
      `<button class="chip on" data-src="${code}">${SOURCE_LABEL[code] || code} <b>${n}</b></button>`,
  )
  .join("");

const html = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>怪物库全量查询 · ${all.length} 只</title>
<style>
${css}
:root{color-scheme:dark}
body{margin:0;background:#11151c;color:#d8dee9;font-family:system-ui,"Microsoft YaHei",sans-serif}
header{position:sticky;top:0;z-index:9;background:#141922f2;backdrop-filter:blur(8px);border-bottom:1px solid #2a3140;padding:10px 16px}
.hrow{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
h1{font-size:15px;margin:0;font-weight:600;letter-spacing:.03em}
.meta{font-size:12px;color:#8b96a8}
#q{flex:1 1 260px;min-width:180px;padding:8px 10px;border-radius:6px;border:1px solid #2f3948;background:#0e131a;color:#d8dee9;font-size:13px}
#q:focus{outline:none;border-color:#4c6ef5}
select{padding:7px 8px;border-radius:6px;border:1px solid #2f3948;background:#0e131a;color:#d8dee9;font-size:13px}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.chip{cursor:pointer;font-size:12px;padding:4px 9px;border-radius:999px;border:1px solid #2f3948;background:#0e131a;color:#9aa6b8}
.chip b{font-weight:600;color:#64748b}
.chip.on{border-color:#3d7eff;background:#132038;color:#cfe0ff}
.chip.on b{color:#7aa7ff}
main{padding:16px;display:grid;grid-template-columns:repeat(auto-fill,minmax(430px,1fr));gap:14px;align-items:start}
.card{background:#1a2029;border:1px solid #262d3a;border-radius:8px;padding:8px 10px 4px}
.card-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;gap:8px}
.src-tag{font-size:11px;padding:2px 8px;border-radius:999px;background:#22304a;color:#9fc0ff}
.cr-tag{font-size:11px;color:#8b96a8;letter-spacing:.04em}
.sb{width:100%}
#more{grid-column:1/-1;margin:8px auto 40px;padding:10px 22px;border-radius:8px;border:1px solid #2f3948;
  background:#161d28;color:#cfe0ff;font-size:13px;cursor:pointer}
#more:hover{border-color:#3d7eff}
#empty{display:none;padding:40px;text-align:center;color:#8b96a8;font-size:14px;grid-column:1/-1}
@media (max-width:640px){main{grid-template-columns:1fr;padding:10px}}
</style></head>
<body>
<header>
  <div class="hrow">
    <h1>怪物库全量查询</h1>
    <span class="meta" id="stat">${all.length} 只 · ${Object.keys(counts).length} 个来源</span>
    <input id="q" placeholder="搜中文名 / 英文名（空格分隔多条件）…">
    <select id="cr">
      <option value="all">全部 CR</option>
      <option value="0-1">CR 0–1</option>
      <option value="2-4">CR 2–4</option>
      <option value="5-10">CR 5–10</option>
      <option value="11-16">CR 11–16</option>
      <option value="17-99">CR 17+</option>
      <option value="na">无 CR</option>
    </select>
  </div>
  <div class="chips" id="chips">${chips}</div>
</header>
<main id="list"></main>
<div id="empty">没有匹配的怪物</div>
<script id="data" type="application/json">${JSON.stringify(all).replace(/</g, "\\u003c")}</script>
<script>
${i18nSrc}
${sbSrc}
</script>
<script>
const LABEL = ${JSON.stringify(SOURCE_LABEL)};
const DATA = JSON.parse(document.getElementById('data').textContent);
const q = document.getElementById('q');
const crSel = document.getElementById('cr');
const stat = document.getElementById('stat');
const empty = document.getElementById('empty');
const list = document.getElementById('list');
const chips = Array.from(document.querySelectorAll('.chip'));
const active = new Set(chips.map(c => c.dataset.src));
const PAGE = 40;

function crValue(v) {
  const s = String(v ?? '').trim();
  if (!s || s === '—') return -1;
  const fr = s.match(/^(\\d+)\\s*\\/\\s*(\\d+)$/);
  if (fr) return Number(fr[1]) / Number(fr[2]);
  const n = parseFloat(s);
  return Number.isFinite(n) ? n : -1;
}
function crOk(v) {
  const mode = crSel.value;
  if (mode === 'all') return true;
  if (mode === 'na') return v < 0;
  const [a, b] = mode.split('-').map(Number);
  return v >= a && v <= b;
}

let hits = [], shown = 0;
function render(reset) {
  if (reset) { list.innerHTML = ''; shown = 0; }
  const frag = document.createDocumentFragment();
  const end = Math.min(shown + PAGE, hits.length);
  for (let i = shown; i < end; i++) {
    const m = hits[i];
    const el = document.createElement('section');
    el.className = 'card';
    el.innerHTML = '<div class="card-head"><span class="src-tag">'
      + (LABEL[m.source] || m.source) + '</span><span class="cr-tag">CR '
      + (m.cr ?? '—') + '</span></div><div class="card-body">' + renderStatBlock(m) + '</div>';
    frag.appendChild(el);
  }
  shown = end;
  let more = document.getElementById('more');
  if (more) more.remove();
  list.appendChild(frag);
  if (shown < hits.length) {
    const b = document.createElement('button');
    b.id = 'more';
    b.textContent = '加载更多（还有 ' + (hits.length - shown) + ' 只）';
    b.onclick = () => render(false);
    list.appendChild(b);
  }
  empty.style.display = hits.length ? 'none' : 'block';
}

function apply() {
  const terms = q.value.trim().toLowerCase().split(/\\s+/).filter(Boolean);
  hits = DATA.filter(m => active.has(m.source)
    && crOk(crValue(m.cr))
    && terms.every(t => ((m.name || '') + ' ' + (m.ENG_name || '')).toLowerCase().includes(t)));
  stat.textContent = hits.length === DATA.length
    ? DATA.length + ' 只 · 全部显示'
    : hits.length + ' / ' + DATA.length + ' 只匹配';
  render(true);
  window.scrollTo({ top: 0, behavior: 'instant' });
}

chips.forEach(btn => btn.addEventListener('click', () => {
  const k = btn.dataset.src;
  if (active.has(k)) { active.delete(k); btn.classList.remove('on'); }
  else { active.add(k); btn.classList.add('on'); }
  apply();
}));
let timer;
q.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(apply, 120); });
crSel.addEventListener('change', apply);
apply();
</script>
</body></html>`;

fs.writeFileSync(OUT, html);
console.log("写出", OUT, (html.length / 1024 / 1024).toFixed(1) + " MB", "怪物", all.length);
