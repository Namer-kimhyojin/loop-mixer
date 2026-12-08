#!/usr/bin/env python3
"""Build the Loop Mixer site: one static page per language.

Edit src/strings.json (text) or src/site.css (style), then run:

    python tools/build.py

It writes index.html (English), <lang>/index.html for the other languages,
sitemap.xml, and the share images in img/og/ (needs Pillow for those).
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://namer-kimhyojin.github.io/loop-mixer/"
STORE = "https://apps.microsoft.com/detail/9NJWJKKV7HK5"
GITHUB = "https://github.com/namer-kimhyojin/loop-mixer/issues"
LANGS = ["en", "ko", "ja", "zh-Hans", "de", "fr", "es", "pt-BR"]
NAMES = {"en": "English", "ko": "한국어", "ja": "日本語", "zh-Hans": "简体中文", "de": "Deutsch",
         "fr": "Français", "es": "Español", "pt-BR": "Português (Brasil)"}
OG_LOCALE = {"en": "en_US", "ko": "ko_KR", "ja": "ja_JP", "zh-Hans": "zh_CN", "de": "de_DE",
             "fr": "fr_FR", "es": "es_ES", "pt-BR": "pt_BR"}
ROWS = [("#FF5A36", "rgba(255,90,54,.5)"), ("#19D3C5", "rgba(25,211,197,.5)"),
        ("#9B6BFF", "rgba(155,107,255,.5)"), ("#FFB627", "rgba(255,182,39,.5)")]
# (feature index, screenshot index) for the two pads in each row
PADS = [[(0, 0), (3, 0)], [(2, 2), (1, 2)], [(6, 5), (4, 3)], [(5, 4), (7, 1)]]
STEP_COLORS = ["#FF5A36", "#19D3C5", "#FFB627"]
WHO_COLORS = ["#FF5A36", "#19D3C5", "#9B6BFF", "#FFB627"]
LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="3" y="21" width="26" height="7" rx="2" fill="#FF5A36"/>'
        '<rect x="6" y="14" width="20" height="6" rx="2" fill="#19D3C5"/><rect x="9" y="8" width="14" height="5" rx="2" fill="#9B6BFF"/>'
        '<rect x="12" y="3" width="8" height="4" rx="1" fill="#FFB627"/></svg>')
# Demo songs in audio/ (rendered from the app's sound sets): (file, name, colour)
TRACKS = [("hype-pop", "Hype Pop", "#FF5A36"), ("neon-house", "Neon House", "#19D3C5"),
          ("midnight-lofi", "Midnight Lo-Fi", "#9B6BFF")]
INSIDE_COLORS = ["#FF5A36", "#FFB627", "#19D3C5", "#9B6BFF", "#19D3C5", "#FF5A36"]
PLAY_ICON = ('<svg viewBox="0 0 20 20" aria-hidden="true"><path class="i-play" d="M6 3.5v13l11-6.5z" fill="currentColor"/>'
             '<path class="i-pause" d="M5 3.5h3.5v13H5zM11.5 3.5H15v13h-3.5z" fill="currentColor"/></svg>')


def wave_svg(peaks):
    bars = "".join(f'<rect x="{i + .2:.1f}" y="{20 - (p * 18 + 1):.1f}" width=".6" height="{p * 36 + 2:.1f}" rx=".3"/>'
                   for i, p in enumerate(peaks))
    return f'<svg viewBox="0 0 {len(peaks)} 40" preserveAspectRatio="none" aria-hidden="true">{bars}</svg>'


# Microsoft Store promo redemption links (public on purpose: first come, first served)
PROMO = "https://go.microsoft.com/fwlink/?LinkId=532540&mstoken="
LOOP_CODE = "JGC7T-VKKX4-VFP2C-CX4YR-MF22Z"
# Other apps by the same developer: (name, website, Microsoft Store id, icon, promo code)
OTHER_APPS = [
    ("Air Calendar", "https://namer-kimhyojin.github.io/DARK-CALENDAR/", "9MXQ08RF22K8", "WDPX6-Q26HH-7TY7C-DTTG2-FCR9Z",
     "img/apps/air-calendar.png"),
    ("Screen Pet", "https://namer-kimhyojin.github.io/screen-pet/", "9N560J0PX283", "HH4PT-VFTJH-3TDVF-9W6GY-VYJHZ",
     "img/apps/screen-pet.png"),
    ("Screen Oddity", "https://namer-kimhyojin.github.io/screen-oddity/", "9NXHNC1T0S8J", "H26QH-6XYMY-CV7PF-R37WH-FGQ6Z",
     "img/apps/screen-oddity.png"),
]
WIN = ('<svg viewBox="0 0 20 20" aria-hidden="true"><rect x="1" y="1" width="8.5" height="8.5" fill="currentColor"/>'
       '<rect x="10.5" y="1" width="8.5" height="8.5" fill="currentColor"/><rect x="1" y="10.5" width="8.5" height="8.5" fill="currentColor"/>'
       '<rect x="10.5" y="10.5" width="8.5" height="8.5" fill="currentColor"/></svg>')

e = html.escape


def url(lang):
    return SITE if lang == "en" else f"{SITE}{lang}/"


def get_buttons(d):
    return (f'<div class="get"><a class="buy" href="{STORE}">{WIN}<span>{e(d["store"])}</span></a>\n'
            f'<a class="free" href="{PROMO}{LOOP_CODE}">{e(d["free_code"])}</a>\n'
            f'<span class="soon"><b>{e(d["play"])}</b><span>{e(d["soon"])}</span></span></div>')


def page(lang, d, css, tracks):
    up = "" if lang == "en" else "../"
    q = "" if lang == "en" else f"?lang={lang}"
    alts = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{url(l)}">' for l in LANGS)
    ld = json.dumps({
        "@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Loop Mixer",
        "description": d["short"], "url": url(lang), "inLanguage": lang, "image": f"{SITE}img/og/{lang}.png",
        "applicationCategory": "MultimediaApplication", "operatingSystem": "Windows",
        "downloadUrl": STORE, "installUrl": STORE,
    }, ensure_ascii=False)

    rows = []
    for r, (c, spill) in enumerate(ROWS):
        pads = "".join(
            f'<button class="pad" type="button" data-f="{f}" data-s="{s}" aria-pressed="{"true" if (r, i) == (0, 0) else "false"}" '
            f'aria-controls="screen">{e(d["feats"][f])}</button>' for i, (f, s) in enumerate(PADS[r]))
        rows.append(f'<div class="row" style="--c:{c};--spill:{spill}"><div class="rowname"><i></i><span>{e(d["rows"][r])}</span></div>{pads}</div>')

    steps = "".join(f'<li style="--c:{c}"><b>{e(t)}</b><p>{e(p)}</p></li>' for c, (t, p) in zip(STEP_COLORS, d["how"]))
    who = "".join(f'<li style="--c:{c}"><b>{e(t)}</b><p>{e(p)}</p></li>' for c, (t, p) in zip(WHO_COLORS, d["who"]))
    links = {"privacy": f'<a href="{up}privacy/{q}">{e(d["faq_privacy"])}</a>',
             "github": f'<a href="{GITHUB}">GitHub</a>'}
    faq = "".join(f'<details><summary>{e(qq)}</summary><p>{e(a).replace("{privacy}", links["privacy"]).replace("{github}", links["github"])}</p></details>'
                  for qq, a in d["faq"])
    apps = "".join(
        f'<li><img src="{up}{icon}" width="56" height="56" alt="" loading="lazy"><div><b>{name}</b><p>{e(desc)}</p>'
        f'<span class="links"><a href="{site}">{e(d["more_site"])}</a><a href="https://apps.microsoft.com/detail/{sid}">Microsoft Store</a><a class="free" href="{PROMO}{code}">{e(d["free_code"])}</a></span></div></li>'
        for (name, site, sid, code, icon), desc in zip(OTHER_APPS, d["more_apps"]))
    track_cards = "".join(
        f'<li class="track" style="--c:{c}"><div class="top"><button class="play" type="button" aria-label="{e(d["play_l"])} {name}">{PLAY_ICON}</button>'
        f'<div><b>{name}</b><span>{tracks[f]["dur"] // 60}:{tracks[f]["dur"] % 60:02d}</span></div></div>'
        f'<div class="wave">{wave_svg(tracks[f]["peaks"])}<div class="prog">{wave_svg(tracks[f]["peaks"])}</div></div>'
        f'<audio preload="none" src="{up}audio/{f}.m4a"></audio></li>'
        for f, name, c in TRACKS)
    shots_caps = d["caps"][:5] + [d["padcap"]["6"]]
    gallery = "".join(
        f'<figure><img src="{up}img/{lang}_{i + 1}.webp" width="1600" height="900" loading="lazy" alt="{e(t)}"><figcaption>{e(t)}</figcaption></figure>'
        for i, t in enumerate(shots_caps))
    inside = "".join(f'<li style="--c:{c}"><b>{e(t)}</b><p>{e(b[:1].upper() + b[1:])}</p></li>'
                     for c, (t, b) in zip(INSIDE_COLORS, d["inside"]))
    facts = "".join(f"<li>{e(x)}</li>" for x in d["facts"])
    opts = "".join(f'<option value="{l}"{" selected" if l == lang else ""}>{NAMES[l]}</option>' for l in LANGS)
    js_data = json.dumps({"caps": d["caps"], "padcap": d["padcap"]}, ensure_ascii=False)

    # Only the English root page sends visitors on to their own language.
    redirect = "" if lang != "en" else f"""<script>(function(){{var L={json.dumps(LANGS)},t;try{{var q=new URLSearchParams(location.search).get('lang');
if(q){{if(q!=='en'&&L.indexOf(q)>=0)location.replace(q+'/'+location.hash);return}}
t=localStorage.getItem('lm-lang');if(!t){{var n=navigator.languages||[navigator.language];for(var i=0;i<n.length;i++){{var s=(n[i]||'').toLowerCase(),b=s.split('-')[0];
if(s.indexOf('zh')===0){{t='zh-Hans';break}}if(s.indexOf('pt')===0){{t='pt-BR';break}}for(var j=0;j<L.length;j++)if(L[j].toLowerCase()===b){{t=L[j];break}}if(t)break}}}}
if(t&&t!=='en'&&L.indexOf(t)>=0)location.replace(t+'/'+location.hash)}}catch(x){{}}}})()</script>
"""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{redirect}<title>{e(d["title"])}</title>
<meta name="description" content="{e(d["short"])}">
<meta name="theme-color" content="#07070B">
<link rel="canonical" href="{url(lang)}">
{alts}
<link rel="alternate" hreflang="x-default" href="{SITE}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Loop Mixer">
<meta property="og:title" content="{e(d["title"])}">
<meta property="og:description" content="{e(d["short"])}">
<meta property="og:url" content="{url(lang)}">
<meta property="og:locale" content="{OG_LOCALE[lang]}">
<meta property="og:image" content="{SITE}img/og/{lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(d["caps"][0])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<script type="application/ld+json">{ld}</script>
<style>
{css.replace('url("fonts/', f'url("{up}fonts/')}</style>
</head>
<body>
<header><a class="mark" href="./">{LOGO}<span>Loop Mixer</span></a>
<label class="lang"><span id="langlabel">{e(d["lang"])}</span><select id="lang" aria-labelledby="langlabel">{opts}</select></label></header>
<main>
<section class="hero">
<div class="head"><h1>{e(d["headline"])}</h1>
<p class="promise">{e(d["short"])}</p></div>
<div class="walls"><div class="wall">{"".join(rows)}</div>
<p class="hint">{e(d["hint"])}</p></div>
<div class="gets">{get_buttons(d)}
<button class="listen" id="heroListen" type="button">{PLAY_ICON}<span>{e(d["hero_listen"])}</span></button>
<ul class="facts">{facts}</ul></div>
<figure class="screen" id="screen" style="--spill:rgba(255,90,54,.5)">
<div class="frame"><img id="shot" src="{up}img/{lang}_1.webp" width="1600" height="900" alt="{e(d["caps"][0])}"></div>
<figcaption><strong id="cap">{e(d["caps"][0])}</strong></figcaption>
</figure>
</section>
<section class="band" id="listen" aria-labelledby="h-listen"><h2 id="h-listen">{e(d["listen_t"])}</h2><p class="sub">{e(d["listen_sub"])}</p><ul class="tracks">{track_cards}</ul></section>
<section class="band" aria-labelledby="h-how"><h2 id="h-how">{e(d["how_t"])}</h2><ol class="cards steps">{steps}</ol></section>
<section class="band" aria-labelledby="h-gallery"><div class="gtop"><h2 id="h-gallery">{e(d["gallery_t"])}</h2><span class="arrows"><button type="button" class="arrow" data-dir="-1" aria-label="&larr;">&larr;</button><button type="button" class="arrow" data-dir="1" aria-label="&rarr;">&rarr;</button></span></div><div class="gallery" id="gallery" tabindex="0">{gallery}</div></section>
<section class="band" aria-labelledby="h-inside"><h2 id="h-inside">{e(d["inside_t"])}</h2><ul class="cards inside">{inside}</ul></section>
<section class="band" aria-labelledby="h-who"><h2 id="h-who">{e(d["who_t"])}</h2><ul class="cards who">{who}</ul></section>
<section class="band faq" aria-labelledby="h-faq"><h2 id="h-faq">{e(d["faq_t"])}</h2>{faq}</section>
<section class="band final" aria-labelledby="h-cta"><h2 id="h-cta">{e(d["cta"])}</h2>{get_buttons(d)}</section>
<section class="band" aria-labelledby="h-more"><h2 id="h-more">{e(d["more_t"])}</h2><ul class="apps">{apps}</ul></section>
</main>
<footer><a href="{up}privacy/{q}">{e(d["privacy"])}</a><a href="{up}licenses/{q}">{e(d["licences"])}</a><a href="{up}press/">{e(d["press"])}</a><a href="{GITHUB}">{e(d["support"])}</a><span>© 2026 Loop Mixer</span></footer>
<script>
const LANG={json.dumps(lang)},UP={json.dumps(up)},C={js_data},PL={json.dumps([d["play_l"], d["pause_l"]], ensure_ascii=False)},$=id=>document.getElementById(id);
$('lang').addEventListener('change',e=>{{const v=e.target.value;try{{localStorage.setItem('lm-lang',v)}}catch(x){{}}location.href=UP+(v==='en'?'':v+'/')}});
function show(btn){{document.querySelectorAll('.pad').forEach(p=>p.setAttribute('aria-pressed',String(p===btn)));
 const f=+btn.dataset.f,s=+btn.dataset.s,t=C.padcap[f]||C.caps[s];
 $('screen').style.setProperty('--spill',btn.closest('.row').style.getPropertyValue('--spill'));
 $('cap').textContent=t;const img=$('shot'),src=`${{UP}}img/${{LANG}}_${{s+1}}.webp`;img.alt=t;
 if(img.getAttribute('src')!==src){{img.classList.add('out');const n=new Image();n.src=src;
  n.decode().catch(()=>{{}}).then(()=>{{img.src=src;img.classList.remove('out')}})}}}}
document.querySelectorAll('.pad').forEach(p=>p.addEventListener('click',()=>show(p)));
let cur=null;
document.querySelectorAll('.track').forEach(t=>{{const a=t.querySelector('audio'),b=t.querySelector('.play'),w=t.querySelector('.wave'),n=t.querySelector('b').textContent;
 const go=()=>{{if(cur&&cur!==a)cur.pause();cur=a;a.play().catch(()=>{{}})}};
 b.addEventListener('click',()=>a.paused?go():a.pause());
 a.addEventListener('play',()=>{{t.classList.add('on');b.setAttribute('aria-label',PL[1]+' '+n)}});
 a.addEventListener('pause',()=>{{t.classList.remove('on');b.setAttribute('aria-label',PL[0]+' '+n)}});
 a.addEventListener('timeupdate',()=>{{if(a.duration)w.style.setProperty('--p',(a.currentTime/a.duration*100)+'%')}});
 a.addEventListener('ended',()=>{{a.currentTime=0;w.style.setProperty('--p','0%')}});
 w.addEventListener('click',ev=>{{const r=w.getBoundingClientRect(),x=(ev.clientX-r.left)/r.width;
  const seek=()=>{{a.currentTime=x*a.duration}};if(a.duration)seek();else a.addEventListener('loadedmetadata',seek,{{once:true}});if(a.paused)go()}})}});
$('heroListen').addEventListener('click',()=>{{$('listen').scrollIntoView({{behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'}});
 const b=document.querySelector('.track .play'),a=document.querySelector('.track audio');if(a.paused)b.click()}});
document.querySelectorAll('.arrow').forEach(b=>b.addEventListener('click',()=>{{const g=$('gallery'),f=g.querySelector('figure');g.scrollBy({{left:+b.dataset.dir*(f.offsetWidth+16),behavior:'smooth'}})}}));
for(let i=2;i<=6;i++){{const p=new Image();p.src=`${{UP}}img/${{LANG}}_${{i}}.webp`}}
</script>
</body>
</html>
"""


def press_page(strings, css):
    d = strings["en"]
    css = css.split("/* sections below the hero */")[0].replace('url("fonts/', 'url("../fonts/')
    shots = "".join(
        f'<li><b>{NAMES[l]}</b> ' + " ".join(f'<a href="../img/{l}_{i}.webp">{i}</a>' for i in range(1, 7)) + "</li>"
        for l in LANGS)
    feats = "".join(f"<li>{e(f)}</li>" for f in d["feats"])
    facts = [("Developer", "Independent developer"),
             ("Platforms", "Windows (x64, ARM64) via Microsoft Store. Android coming soon"),
             ("Languages", ", ".join(NAMES[l] for l in LANGS)),
             ("Business model", "One purchase. No ads, no accounts, no in-app purchases"),
             ("Website", f'<a href="{SITE}">{SITE}</a>'),
             ("Microsoft Store", f'<a href="{STORE}">{STORE}</a>'),
             ("Contact", f'<a href="{GITHUB}">GitHub issues</a>')]
    rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in facts)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Loop Mixer press kit</title>
<meta name="description" content="Facts, description, logo and screenshots of Loop Mixer for press and creators.">
<meta name="theme-color" content="#07070B">
<link rel="canonical" href="{SITE}press/">
<meta property="og:title" content="Loop Mixer press kit">
<meta property="og:image" content="{SITE}img/og/en.png">
<link rel="icon" href="../icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../apple-touch-icon.png">
<style>
{css}article{{max-width:820px;padding:20px 0 40px}}h1{{max-width:none}}h2{{font-size:26px;margin:40px 0 12px}}
p,li,td{{color:var(--text2)}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;vertical-align:top;padding:10px 0;border-bottom:1px solid var(--line)}}
th{{width:190px;color:var(--text3);font-weight:500;padding-right:16px}}.icons{{display:flex;gap:20px;align-items:center;flex-wrap:wrap}}.icons img{{width:96px;height:96px}}
li b{{color:var(--text);display:inline-block;min-width:170px}}ul{{padding-left:20px}}li a{{margin-right:8px}}
</style>
</head>
<body>
<header><a class="mark" href="../">{LOGO}<span>Loop Mixer</span></a></header>
<main><article>
<h1>Press kit</h1>
<p>Everything you need to write about Loop Mixer. You may use the logo and screenshots below in articles, reviews and videos about the app.</p>
<h2>In one line</h2>
<p>{e(d["short"])}</p>
<h2>About</h2>
<p>Loop Mixer is a tap-to-make music toy for Windows. You tap squares on a grid to build beats, bass, chords and melody, and whatever you tap fits. Record your voice, a clap or any sound and play it as an instrument on pads and keys, or turn a mouth beat into a drum pattern. Pick from 14 instruments and 12 sound sets, then save the finished song as M4A, FLAC or WAV. It works fully offline, with no accounts, no ads and no data collection.</p>
<h2>Facts</h2>
<table>{rows}</table>
<h2>Features</h2>
<ul>{feats}</ul>
<h2>Logo</h2>
<div class="icons"><img src="loop-mixer-icon.svg" alt="Loop Mixer icon">
<p><a href="loop-mixer-icon.svg">SVG</a> · <a href="loop-mixer-icon-1024.png">PNG 1024×1024</a></p></div>
<h2>Screenshots</h2>
<p>1600×900 WebP, one set per language.</p>
<ul>{shots}</ul>
<p>Share images (1200×630 PNG): {" ".join(f'<a href="../img/og/{l}.png">{l}</a>' for l in LANGS)}</p>
</article></main>
<footer><a href="../privacy/">Privacy</a><a href="../licenses/">Licences</a><a href="{GITHUB}">Support</a><span>© 2026 Loop Mixer</span></footer>
</body>
</html>
"""


def sitemap():
    def entry(loc, alts):
        a = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for l, u in alts)
        return f"<url><loc>{loc}</loc>{a}</url>"
    alts = [(l, url(l)) for l in LANGS] + [("x-default", SITE)]
    items = [entry(url(l), alts) for l in LANGS] + [entry(f"{SITE}{p}/", []) for p in ("privacy", "licenses", "press")]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(items) + "\n</urlset>\n")


def og_images():
    try:
        from PIL import Image
    except ImportError:
        print("Pillow not installed: share images skipped")
        return
    out = ROOT / "img" / "og"
    out.mkdir(exist_ok=True)
    for l in LANGS:
        im = Image.open(ROOT / "img" / f"{l}_1.webp").convert("RGB")
        w = 1200
        h = round(im.height * w / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        top = (h - 630) // 2
        im.crop((0, top, w, top + 630)).save(out / f"{l}.png", optimize=True)


def main():
    strings = json.loads((ROOT / "src" / "strings.json").read_text(encoding="utf-8"))
    css = (ROOT / "src" / "site.css").read_text(encoding="utf-8")
    tracks = json.loads((ROOT / "src" / "tracks.json").read_text(encoding="utf-8"))
    for l in LANGS:
        dest = ROOT / "index.html" if l == "en" else ROOT / l / "index.html"
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(page(l, strings[l], css, tracks), encoding="utf-8", newline="\n")
    (ROOT / "press" / "index.html").write_text(press_page(strings, css), encoding="utf-8", newline="\n")
    (ROOT / "sitemap.xml").write_text(sitemap(), encoding="utf-8", newline="\n")
    og_images()
    print("built", ", ".join(LANGS))


if __name__ == "__main__":
    main()
