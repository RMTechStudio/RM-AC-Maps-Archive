import json, os, html, re, collections
BASE = os.path.expanduser('~/workspace/rm-ac-maps-archive')
maps = json.load(open(f'{BASE}/maps.json'))
maps = [m for m in maps if m['cat'] != '賽道' and m['name'] != '我的賽道']
json.dump(maps, open(f'{BASE}/maps.json', 'w'), ensure_ascii=False, indent=1)
cats = ['全部', '台灣山路', '海岸', '城市高速', '機場', '國外', '測試']
tabs = [('全部', '全部地圖'), ('台灣道路', '台灣道路'), ('機場', '機場'), ('國外', '國外'), ('測試', '測試')]
def in_tab(m, t):
    if t == '全部': return True
    if t == '台灣道路': return m['cat'] in ('台灣山路', '海岸', '城市高速')
    return m['cat'] == t
tab_counts = {t: sum(in_tab(m, t) for m in maps) for t, _ in tabs}
cat_counts = collections.Counter(m['cat'] for m in maps)
total_km = sum(m['km'] for m in maps)
total_imgs = sum(len(m['images']) for m in maps)

def card(m):
    slides = ''.join(f'<img src="{html.escape(p)}" alt="{html.escape(m["name"])} 路段 {i+1}" loading="lazy" draggable="false">'
                     for i, p in enumerate(m['images']))
    dots = ''.join('<i class="on"></i>' if i == 0 else '<i></i>' for i in range(len(m['images'])))
    status = '<span class="ok">驗證通過</span>' if m['passed'] else '<span class="warn">驗證未全過</span>'
    tab = '台灣道路' if m['cat'] in ('台灣山路', '海岸', '城市高速') else m['cat']
    return f'''<article class="card" data-cat="{m['cat']}" data-tab="{tab}" data-name="{html.escape(m['name'].lower())}">
<div class="car"><div class="track">{slides}</div><span class="count">1 / {len(m['images'])}</span><span class="hint">左右滑看不同路段</span><span class="dots">{dots}</span></div>
<div class="body"><div class="meta"><span class="tag">{m['cat']}</span>{status}</div><h3>{html.escape(m['name'])}</h3>
<p>{m['km']:.1f} km · {m['date']} · 未 AC 實機</p>
<button class="dl" data-asset="{m['asset']}" data-mb="{round(m['mb'])}">下載 zip · {round(m['mb'])} MB</button></div></article>'''

cards = ''.join(card(m) for m in maps)
featured_names = ['國道一號市區段（台北到桃園）', '台11線花蓮到豐濱第一段', '武嶺台14甲 翠峰到武嶺',
                  '蘭嶼環島公路（開元港環島）', '國道六號霧峰到埔里', '太魯閣中橫台8 天祥到燕子口']
by_name = {m['name']: m for m in maps}
featured = ''.join(card(by_name[n]) for n in featured_names if n in by_name)

ranked = sorted(maps, key=lambda m: -m['km'])
rank_rows = ''
for i, m in enumerate(ranked, 1):
    rank_rows += f'''<div class="row" data-cat="{m['cat']}" data-km="{m['km']}" data-mb="{m['mb']:.1f}" data-date="{m['date']}" data-imgs="{len(m['images'])}">
<span class="no">{i}</span><img src="{m['thumb']}" alt="{html.escape(m['name'])}" loading="lazy">
<div class="rinfo"><b>{html.escape(m['name'])}</b><span>{m['cat']} · {m['date']}</span></div>
<span class="rstat"><b class="rval">{m['km']:.1f}</b><span class="runit">km</span></span>
<button class="dl small" data-asset="{m['asset']}" data-mb="{round(m['mb'])}">下載 · {round(m['mb'])} MB</button></div>'''

tab_html = ''.join(f'<button class="tab{" on" if t == "全部" else ""}" data-tab="{t}">{label}<b>{tab_counts[t]}</b></button>' for t, label in tabs)
chip_html = ''.join(f'<button class="chip{" on" if c == "全部" else ""}" data-cat="{c}">{c}' + (f' {cat_counts[c]}' if c != '全部' else '') + '</button>' for c in cats)
rank_chip_html = ''.join(f'<button class="chip rchip{" on" if c == "全部" else ""}" data-cat="{c}">{c}</button>' for c in cats)

doc = f'''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RM AC 地圖檔案庫</title>
<meta name="description" content="這裡的地圖全部由 RM AC 地圖生成網站自動生成：選真實道路，程式自動抓資料建模，直接下載。">
<style>
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}
body{{font-family:system-ui,-apple-system,"Noto Sans TC",sans-serif;background:#0b0d10;color:#f2f3f5;margin:0}}
a{{color:#ff6b61}}
nav{{position:sticky;top:0;z-index:20;background:rgba(11,13,16,.88);backdrop-filter:blur(12px);border-bottom:1px solid #1e232b}}
.nav-in{{max-width:1280px;margin:auto;padding:0 24px;display:flex;align-items:center;gap:8px;min-height:60px}}
.logo{{font-weight:900;letter-spacing:.04em;margin-right:auto;white-space:nowrap}}.logo b{{color:#ff3b30}}
.pagetab{{padding:9px 16px;border-radius:999px;border:none;background:none;color:#aeb6c0;font-size:16px;font-weight:700;cursor:pointer;white-space:nowrap}}
.pagetab.on{{background:#ff3b30;color:#fff}}
.page{{display:none}}.page.on{{display:block}}
.hero{{position:relative;overflow:hidden}}
.hero::before{{content:"";position:absolute;inset:0;background:url(assets/f6b35fc8/cover.jpg) center/cover;filter:brightness(.42)}}
.hero::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,13,16,.2),#0b0d10)}}
.hero-in{{position:relative;z-index:1;max-width:1280px;margin:auto;padding:64px 24px 60px}}
.badge{{display:inline-block;background:rgba(255,59,48,.18);color:#ff9d94;border:1px solid rgba(255,59,48,.45);padding:6px 14px;border-radius:999px;font-size:14px;font-weight:700}}
h1{{font-size:clamp(36px,6vw,60px);line-height:1.08;margin:20px 0 14px}}h1 b{{color:#ff3b30}}
.sub{{color:#d3d8df;font-size:18px;max-width:680px;line-height:1.7;margin:0}}
.cta{{display:flex;gap:12px;margin-top:30px;flex-wrap:wrap}}
.cta a,.cta button{{padding:14px 26px;border-radius:14px;font-size:17px;font-weight:800;cursor:pointer;text-decoration:none}}
.cta .primary{{background:#ff3b30;color:#fff;border:none}}
.cta .ghost{{background:rgba(0,0,0,.45);color:#fff;border:1px solid rgba(255,255,255,.4)}}
.stats{{display:flex;gap:34px;margin-top:38px;flex-wrap:wrap}}
.stats div b{{display:block;font-size:28px}}.stats div span{{color:#aeb6c0;font-size:13px}}
.wrap{{max-width:1280px;margin:auto;padding:8px 24px 52px}}
h2.sec{{font-size:28px;margin:38px 0 6px}}.sec-sub{{color:#9aa3ad;margin:0 0 18px;line-height:1.65}}
.steps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px;margin-top:18px}}
.step{{background:#14181e;border:1px solid #23282f;border-radius:18px;padding:22px}}
.step b.no2{{display:inline-flex;width:34px;height:34px;border-radius:50%;background:#ff3b30;color:#fff;align-items:center;justify-content:center;font-size:17px}}
.step h4{{margin:14px 0 8px;font-size:18px}}.step p{{color:#9aa3ad;line-height:1.65;margin:0;font-size:15px}}
.tabs{{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;border-bottom:1px solid #23282f;margin-top:14px}}
.tabs::-webkit-scrollbar{{display:none}}
.tab{{flex:0 0 auto;padding:13px 18px;background:none;border:none;border-bottom:3px solid transparent;color:#9aa3ad;font-size:17px;font-weight:700;cursor:pointer}}
.tab b{{font-size:13px;background:#1d2127;border-radius:999px;padding:2px 8px;margin-left:7px;color:#c7ccd4}}
.tab.on{{color:#fff;border-bottom-color:#ff3b30}}.tab.on b{{background:#ff3b30;color:#fff}}
.tools{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:18px 0 6px}}
input,select{{padding:11px 15px;border-radius:12px;border:1px solid #2b313a;background:#14181e;color:#fff;font-size:16px;outline:none}}
input{{flex:1;min-width:190px}}input:focus,select:focus{{border-color:#ff3b30}}
.chip{{padding:9px 15px;border-radius:999px;border:1px solid #2b313a;background:#14181e;color:#d5d9df;cursor:pointer;font-size:15px}}
.chip.on{{background:#ff3b30;border-color:#ff3b30;color:#fff;font-weight:700}}
.count-line{{color:#9aa3ad;font-size:14px;padding:12px 2px 0}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:20px;padding:16px 0 8px}}
.card{{background:#14181e;border:1px solid #23282f;border-radius:18px;overflow:hidden;transition:transform .18s,border-color .18s}}
.card:hover{{transform:translateY(-3px);border-color:#3a424e}}
.car{{position:relative}}.track{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;-webkit-overflow-scrolling:touch}}
.track::-webkit-scrollbar{{display:none}}.track img{{flex:0 0 100%;width:100%;aspect-ratio:16/9;object-fit:cover;display:block;scroll-snap-align:start;user-select:none}}
.count,.hint{{position:absolute;top:10px;background:rgba(0,0,0,.62);color:#fff;padding:4px 10px;border-radius:999px;font-size:13px;pointer-events:none}}
.count{{right:10px}}.hint{{left:10px}}
.dots{{position:absolute;left:0;right:0;bottom:9px;display:flex;gap:5px;justify-content:center;pointer-events:none}}
.dots i{{width:6px;height:6px;border-radius:50%;background:rgba(255,255,255,.45)}}.dots i.on{{background:#fff}}
.body{{padding:16px 18px 18px}}.meta{{display:flex;gap:8px;align-items:center;font-size:13px}}
.tag{{background:rgba(255,59,48,.16);color:#ff8a80;padding:3px 10px;border-radius:999px;font-weight:700}}
.ok{{color:#5fd68a}}.warn{{color:#ffb340}}
.card h3{{font-size:20px;margin:10px 0 6px;line-height:1.3}}
.body p{{color:#9aa3ad;margin:0 0 15px;font-size:14px}}
.dl{{width:100%;padding:12px;border:none;border-radius:12px;background:#ff3b30;color:#fff;font-size:16px;font-weight:800;cursor:pointer}}
.dl:hover{{background:#e02e24}}
.dl.small{{width:auto;padding:10px 16px;font-size:14px;white-space:nowrap}}
.empty{{display:none;text-align:center;color:#9aa3ad;padding:56px 0;font-size:17px}}
.rows{{display:flex;flex-direction:column;gap:10px;padding-top:16px}}
.row{{display:flex;align-items:center;gap:16px;background:#14181e;border:1px solid #23282f;border-radius:16px;padding:12px 16px 12px 12px}}
.row .no{{font-size:24px;font-weight:900;color:#5b6572;width:44px;text-align:center;flex:0 0 auto}}
.row:nth-child(1) .no{{color:#ffd60a}}.row:nth-child(2) .no{{color:#e5e7eb}}.row:nth-child(3) .no{{color:#f59e0b}}
.row img{{width:128px;aspect-ratio:16/9;object-fit:cover;border-radius:10px;flex:0 0 auto}}
.rinfo{{flex:1;min-width:0}}.rinfo b{{display:block;font-size:17px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.rinfo span{{color:#9aa3ad;font-size:13px}}
.rstat{{text-align:right;flex:0 0 auto}}.rstat b{{font-size:22px}}.rstat span{{color:#9aa3ad;font-size:13px;margin-left:4px}}
.about p{{color:#c7ccd4;line-height:1.85;font-size:17px;max-width:760px}}
.about .box{{background:#14181e;border:1px solid #23282f;border-radius:18px;padding:24px;margin-top:20px;max-width:760px}}
.about .box p{{font-size:15px;color:#9aa3ad;margin:6px 0}}
footer{{border-top:1px solid #23282f;color:#8b939e;font-size:14px;line-height:1.7}}
footer .wrap{{padding-top:24px;padding-bottom:34px}}
@media(max-width:640px){{.nav-in,.wrap,.hero-in{{padding-left:16px;padding-right:16px}}
.pagetab{{padding:8px 11px;font-size:15px}}.logo{{display:none}}
.grid{{grid-template-columns:1fr}}
.row{{display:grid;grid-template-columns:34px 76px minmax(0,1fr) auto;grid-template-areas:"no img info stat" "no img dl dl";column-gap:10px;row-gap:10px;padding:12px}}
.row .no{{grid-area:no;width:auto;font-size:22px;align-self:center}}
.row img{{grid-area:img;width:76px;align-self:center}}
.rinfo{{grid-area:info;align-self:center}}.rinfo b{{white-space:normal;line-height:1.3;font-size:16px}}
.rinfo span{{display:block;margin-top:3px;white-space:nowrap}}
.rstat{{grid-area:stat;align-self:center}}.rstat b{{font-size:18px}}
.row .dl.small{{grid-area:dl;width:100%;padding:10px}}}}
</style></head><body>
<nav><div class="nav-in"><div class="logo">RM <b>AC</b> MAPS</div>
<button class="pagetab on" data-page="home">首頁</button>
<button class="pagetab" data-page="maps">地圖庫</button>
<button class="pagetab" data-page="rank">排行榜</button>
<button class="pagetab" data-page="about">關於</button>
</div></nav>

<section class="page on" id="page-home">
<header class="hero"><div class="hero-in">
<span class="badge">地圖由我們的網站自動生成</span>
<h1>把真實道路<br>開進 <b>Assetto Corsa</b></h1>
<p class="sub">這裡的每一張地圖，都是由 RM AC 地圖生成網站自動生成的：在網站上選一條真實道路，程式自動抓道路、地形與建築資料建模成 AC 地圖。這裡收錄已生成完成的成果，直接下載。</p>
<div class="cta"><button class="primary" data-goto="maps">逛地圖庫</button></div>
<div class="stats"><div><b>{len(maps)}</b><span>張已生成地圖</span></div>
<div><b>{total_km:.0f} km</b><span>總里程</span></div>
<div><b>{total_imgs}</b><span>路段預覽圖</span></div></div>
</div></header>
<div class="wrap">
<h2 class="sec">精選地圖</h2><p class="sec-sub">先看這幾張，每張卡左右滑可以看不同路段。</p>
<div class="grid">{featured}</div>
<h2 class="sec">地圖怎麼生成的？</h2>
<p class="sec-sub">不用手工建模，全部由我們的生成網站自動完成。</p>
<div class="steps">
<div class="step"><b class="no2">1</b><h4>在網站選路線</h4><p>打開生成網站，在地圖上選起點、終點，或框選一整片區域，全球都可以。</p></div>
<div class="step"><b class="no2">2</b><h4>程式自動抓資料</h4><p>自動抓 OpenStreetMap 道路建築、高程地形與街景照片，有官方 3D 模型的國家直接用官方模型。</p></div>
<div class="step"><b class="no2">3</b><h4>自動建模＋驗證</h4><p>道路、橋樑、高架、建築貼圖自動建模，生成後跑完整驗證，通過才交付。</p></div>
<div class="step"><b class="no2">4</b><h4>下載放進 AC</h4><p>完成後寄下載連結到信箱，解壓放進 Assetto Corsa 的 tracks 資料夾就能開。</p></div>
</div></div></section>

<section class="page" id="page-maps"><div class="wrap">
<h2 class="sec">地圖庫</h2>
<p class="sec-sub">全部 {len(maps)} 張都是由我們的網站自動生成的成果。點下載，zip 解壓放進 AC 的 tracks 資料夾。</p>
<nav class="tabs" id="tabs">{tab_html}</nav>
<div class="tools"><input id="q" type="search" placeholder="搜尋地圖名稱…">{chip_html}</div>
<div class="count-line" id="countLine"></div>
<div class="grid" id="grid">{cards}</div>
<div class="empty" id="empty">找不到符合的地圖，換個關鍵字或分類試試。</div>
</div></section>

<section class="page" id="page-rank"><div class="wrap">
<h2 class="sec">排行榜</h2>
<p class="sec-sub">照里程、檔案大小或生成日期排，分類篩選就在這一頁，不用跳頁。</p>
<div class="tools">{rank_chip_html}
<select id="sort"><option value="km">最長里程</option><option value="mb">檔案最大</option>
<option value="date">最新生成</option><option value="imgs">預覽圖最多</option></select></div>
<div class="rows" id="rows">{rank_rows}</div>
<div class="empty" id="rankEmpty">這個分類還沒有地圖。</div>
</div></section>

<section class="page about" id="page-about"><div class="wrap">
<h2 class="sec">關於 RM AC 地圖檔案庫</h2>
<p>這裡收錄的地圖，全部由我們的 RM AC 地圖生成網站自動生成。使用者在網站上選一條真實道路或框選區域，程式就自動抓取道路、地形、建築與街景資料，建模成 Assetto Corsa 可以開的地圖，驗證通過後交付下載。</p>
<p>所以這裡的台灣山路、海岸公路、城市高架、機場和國外路線，都不是手工一張一張做的，而是同一個生成程式跑出來的成果。</p>
<div class="box"><p><b style="color:#f2f3f5">下載方式</b>：點每張卡的下載按鈕，zip 解壓後放進 Assetto Corsa 的 content/tracks 資料夾。</p>
<p><b style="color:#f2f3f5">資料來源</b>：地圖資料 © OpenStreetMap contributors（ODbL），高程與街景照片來自公開圖資，部分國家使用官方 3D 建築模型。</p>
<p><b style="color:#f2f3f5">提醒</b>：所有地圖皆為程式自動生成、未經 AC 實機驗證，路況與實景可能有落差，下載前請自行評估。</p></div>
</div></section>

<footer><div class="wrap">RM AC 地圖生成 · 這裡的地圖全部由我們的網站自動生成<br>
地圖資料 © OpenStreetMap contributors（ODbL）</div></footer>
<script>
let curTab='全部',curCat='全部',rankCat='全部';
const $=id=>document.getElementById(id);
const RELEASE='https://github.com/RMTechStudio/RM-AC-Maps-Archive/releases/download/maps-v1/';
function showPage(p){{
  document.querySelectorAll('.page').forEach(el=>el.classList.toggle('on',el.id==='page-'+p));
  document.querySelectorAll('.pagetab').forEach(el=>el.classList.toggle('on',el.dataset.page===p));
  if(location.hash!=='#'+p)history.replaceState(null,'','#'+p);
  window.scrollTo(0,0);
}}
document.querySelectorAll('.pagetab').forEach(b=>b.onclick=()=>showPage(b.dataset.page));
document.querySelectorAll('[data-goto]').forEach(b=>b.onclick=()=>showPage(b.dataset.goto));
if(['maps','rank','about'].includes(location.hash.slice(1)))showPage(location.hash.slice(1));
document.querySelectorAll('.dl').forEach(b=>b.onclick=()=>location.href=RELEASE+b.dataset.asset);
function apply(){{
  const q=$('q').value.trim().toLowerCase();let n=0;
  document.querySelectorAll('#grid .card').forEach(c=>{{
    const show=(curTab==='全部'||c.dataset.tab===curTab)
      &&(curCat==='全部'||c.dataset.cat===curCat)
      &&(!q||c.dataset.name.includes(q));
    c.style.display=show?'':'none';if(show)n++;}});
  $('empty').style.display=n?'none':'block';
  $('countLine').textContent='顯示 '+n+' / {len(maps)} 張';
}}
$('tabs').addEventListener('click',e=>{{const t=e.target.closest('.tab');if(!t)return;
  curTab=t.dataset.tab;curCat='全部';
  document.querySelectorAll('.tab').forEach(x=>x.classList.toggle('on',x===t));
  document.querySelectorAll('#page-maps .chip').forEach(x=>x.classList.toggle('on',x.dataset.cat==='全部'));
  apply();}});
document.querySelectorAll('#page-maps .chip').forEach(ch=>ch.onclick=()=>{{curCat=ch.dataset.cat;
  document.querySelectorAll('#page-maps .chip').forEach(x=>x.classList.toggle('on',x===ch));apply();}});
$('q').addEventListener('input',apply);apply();
const UNITS={{km:['km',v=>(+v).toFixed(1)],mb:['MB',v=>Math.round(v)],date:['',v=>v.slice(5)],imgs:['張圖',v=>v]}};
function applyRank(){{
  const key=$('sort').value,rows=[...document.querySelectorAll('#rows .row')];
  rows.sort((a,b)=>key==='date'?b.dataset.date.localeCompare(a.dataset.date):b.dataset[key]-a.dataset[key]);
  let n=0;
  rows.forEach(r=>{{const show=rankCat==='全部'||r.dataset.cat===rankCat;
    r.style.display=show?'':'none';
    if(show){{n++;r.querySelector('.no').textContent=n;
      r.querySelector('.rval').textContent=UNITS[key][1](r.dataset[key]);
      r.querySelector('.runit').textContent=UNITS[key][0];}}
    $('rows').appendChild(r);}});
  $('rankEmpty').style.display=n?'none':'block';
}}
document.querySelectorAll('.rchip').forEach(ch=>ch.onclick=()=>{{rankCat=ch.dataset.cat;
  document.querySelectorAll('.rchip').forEach(x=>x.classList.toggle('on',x===ch));applyRank();}});
$('sort').addEventListener('change',applyRank);applyRank();
document.querySelectorAll('.car').forEach(car=>{{
  const track=car.querySelector('.track'),count=car.querySelector('.count'),
        dots=car.querySelectorAll('.dots i'),total=dots.length;
  track.addEventListener('scroll',()=>{{
    const i=Math.min(total-1,Math.round(track.scrollLeft/track.clientWidth));
    count.textContent=(i+1)+' / '+total;
    dots.forEach((d,j)=>d.classList.toggle('on',j===i));}},{{passive:true}});}});
</script>
</body></html>'''
open(f'{BASE}/index.html', 'w').write(doc)
print('maps', len(maps), 'html', len(doc))
