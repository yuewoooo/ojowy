#!/usr/bin/env python3
"""Turns the "content" and "design" folders into the finished website in "docs".
Run:  python build.py      (needs only Python 3, nothing to install)"""
import html, re, shutil, struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT, DESIGN, OUT = ROOT/'content', ROOT/'design', ROOT/'docs'
IMAGES = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
VIDEOS = {'.mp4', '.webm'}
# old address -> page that replaces it
REDIRECTS = {'branding/user-interface': 'ui/quanzheng-capital', 'branding/exhibitions': 'exhibitions/lilan-qingfeng',
             'category/photography': 'category/weltanschauung'}
esc = html.escape

def read(p): return p.read_text(encoding='utf-8-sig').strip()
def fields(p): return dict((k.strip().lower(), v.strip()) for k, v in (l.split(':', 1) for l in read(p).splitlines() if ':' in l))
def slug(p): return re.sub(r'^\d+-', '', p.name)
def folders(p): return sorted(x for x in p.iterdir() if x.is_dir() and x.name != 'thumbs' and not x.name.startswith(('.', '_')))
def images(p): return sorted(x for x in p.iterdir() if x.suffix.lower() in IMAGES and x.stem != 'thumb')

def media(p): return sorted(x for x in p.iterdir() if x.suffix.lower() in IMAGES | VIDEOS and x.stem != 'thumb')

def size(p):
    """Width and height, so pages don't jump while images load."""
    b = p.read_bytes()
    if b[:8] == b'\x89PNG\r\n\x1a\n': return struct.unpack('>II', b[16:24])
    if b[:3] == b'GIF': return struct.unpack('<HH', b[6:10])
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF: i += 1; continue
            m = b[i+1]
            if m == 0xFF: i += 1; continue
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack('>HH', b[i+5:i+9]); return w, h
            if m == 0xD8 or 0xD0 <= m <= 0xD7: i += 2; continue
            i += 2 + struct.unpack('>H', b[i+2:i+4])[0]
    return None

def img(src, path, alt, lazy=True):
    s = size(path); wh = f' width="{s[0]}" height="{s[1]}"' if s else ''
    return f'<img src="{src}" alt="{esc(alt)}"{wh}{" loading=lazy" if lazy else ""}>'

def copy(src, rel):
    dst = OUT/rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, dst)

settings = fields(CONTENT/'settings.txt'); SITE = settings['site name']; URL = settings['address'].rstrip('/')
sections = []
for d in folders(CONTENT):
    if not (d/'section.txt').exists(): continue
    s = fields(d/'section.txt'); s['dir'] = d; s['pages'] = []
    if s['type'] == 'projects':
        for p in folders(d):
            t = read(p/'info.txt').splitlines()
            s['pages'].append({'dir': p, 'name': t[0].lstrip('# '), 'text': [x for x in t[1:] if x.strip()], 'url': f"{s['address']}/{slug(p)}"})
        s['url'] = s['pages'][0]['url']
    else: s['url'] = s['address']
    sections.append(s)
WORK = sections[0]['url']; written = []

def page(url, title, kind, body, left=True, before=''):
    up = '../' * len(url.split('/')) if url else ''
    link = lambda u: (up + u + '/') if u else (up or './')
    menu = ''
    for key, label, u in (('home', 'Home', ''), ('work', 'Work', WORK), ('about', 'About', 'about'), ('contact', 'Contact', 'contact')):
        cur = key == kind or (key == 'work' and kind in ('project', 'grid-page'))
        menu += f'<li class="m-{key}{" current" if cur else ""}"><a href="{link(u)}"{" aria-current=page" if u == url else ""}>{label}</a></li>'
    side = ''
    if left:
        for s in sections:
            inside = any(p['url'] == url for p in s['pages']) or s['url'] == url
            sub = ''
            if s['pages'] and inside:
                sub = '<ul>' + ''.join(f'<li><a href="{link(p["url"])}"{" aria-current=page" if p["url"] == url else ""}>{esc(p["name"])}</a></li>' for p in s['pages']) + '</ul>'
            side += f'<li{" class=open" if inside else ""}><a href="{link(s["url"])}"{" aria-current=page" if s["url"] == url and not s["pages"] else ""}>{esc(s["name"])}</a>{sub}</li>'
        side = f'<nav class="left-menu" aria-label="作品 Work"><details open><summary>作品目录 All work</summary><ul>{side}</ul></details></nav><script>if(matchMedia("(max-width:1240px)").matches)document.querySelector(".left-menu details").open=false;else document.querySelector(".left-menu summary").tabIndex=-1</script>'
    full = SITE if not title else f'{title} – {SITE}'
    foot = '' if kind == 'home' else f'<footer class="site-footer">{esc(settings["footer"])}</footer>'
    doc = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<link rel="canonical" href="{URL}/{url + '/' if url else ''}">
<link rel="icon" href="{up}assets/images/home-black.png">
<link rel="stylesheet" href="{up}assets/style.css">
</head>
<body class="{kind}">
<a class="skip" href="#content">Skip to content</a>
<div id="page">
<div class="phone-bar"><a href="{link('')}"><img src="{up}assets/images/workshop.png" width="125" height="40" alt="YueWoooo's Workshop"></a></div>
<nav class="main-menu" aria-label="Main"><ul>{menu}</ul></nav>
{side}
<div class="site-content" id="content">{before}
<main>
<h1 class="hidden">{esc(title or SITE)}</h1>
{body.replace('{up}', up)}
</main>
</div>
{foot}
</div>
<a href="#page" class="to-top"><img src="{up}assets/images/backtotop.png" width="61" height="26" alt="Back to top"></a>
<script src="{up}assets/site.js"></script>
</body>
</html>
'''
    f = OUT/url/'index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(doc, encoding='utf-8', newline='\n'); written.append(url)

def caption(text):
    return ''.join(f'<h2>{esc(l[2:])}</h2>' if l.startswith('# ') else f'<p>{esc(l)}</p>' for l in text.splitlines() if l.strip())

def main():
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(exist_ok=True)
    for f in DESIGN.rglob('*'):
        if f.is_file(): copy(f, Path('assets')/f.relative_to(DESIGN))
    by = {s['address']: s for s in sections}
    def entry(cls, label, keys):
        li = ''.join(f'<li><a href="{by[k]["url"]}/">{esc(by[k]["name"])}</a></li>' for k in keys if k in by)
        return f'<li class="{cls}"><button type="button">{label}</button><ul>{li}</ul></li>'
    page('', '', 'home', '<ul class="entry">' + entry('none-flat', '非平面 Non-flat', ['special-projects', 'category/posters', 'category/handmade', 'category/curios'])
         + entry('flat', '平面 Flat', ['branding', 'ui', 'exhibitions', 'category/weltanschauung']) + '</ul>', left=False)
    for s in sections:
        for p in s['pages']:
            body = ''
            for k, f in enumerate(images(p['dir'])):
                copy(f, f"{p['url']}/{f.name}")
                body += img(f.name, f, f"{p['name']} {k+1}", k > 1) + '\n'
                note = f.with_suffix('.txt')
                if note.exists(): body += f'<p>{esc(read(note))}</p>\n'
            page(p['url'], p['name'], 'project', body + ''.join(f'<p>{esc(t)}</p>' for t in p['text']))
        if s['type'] in ('objects', 'posters'):
            cells = ''
            for n, p in enumerate(folders(s['dir'])):
                text = read(p/'info.txt') if (p/'info.txt').exists() else '# ' + slug(p)
                pics = media(p); stills = images(p); base = f'{slug(p)}-{p.name.split("-")[0]}'
                if not stills: print('No images in', p); continue
                for f in pics: copy(f, f"{s['url']}/{base}/{f.name}")
                th = next((x for x in p.iterdir() if x.stem == 'thumb'), stills[0]); copy(th, f"{s['url']}/{base}/{th.name}")
                moving = ' class="moving"' if len(pics) > len(stills) else ''
                name = ' '.join(l[2:] for l in text.splitlines() if l.startswith('# '))
                cells += f'<div><a href="{base}/{pics[0].name}" data-images="{"|".join(f"{base}/{f.name}" for f in pics)}"{moving}>{img(f"{base}/{th.name}", th, name, n > 8)}</a><div class="text" hidden>{caption(text)}</div></div>\n'
            page(s['url'], s['name'], 'grid-page', f'<div class="grid" data-kind="{s["type"]}">\n{cells}</div>')
        if s['type'] == 'photos':
            cells = ''
            for n, f in enumerate(media(s['dir'])):
                th = next(iter(sorted((s['dir']/'thumbs').glob(f.stem + '.*'))), None); ext = f.suffix.lower()
                if th is None and ext in VIDEOS: print('Video needs a still picture in thumbs:', f.name); continue
                copy(f, f"{s['url']}/{f.name}"); src = f.name
                if th: copy(th, f"{s['url']}/thumbs/{th.name}"); src = 'thumbs/' + th.name
                kind = ' class="moving" data-type="video"' if ext in VIDEOS else ' class="moving" data-type="gif"' if ext == '.gif' else ''
                alt = re.sub(r'^\d+-', '', f.stem).replace('-', ' ')
                cells += f'<div><a href="{f.name}"{kind}>{img(src, th or f, alt, n > 8)}</a></div>\n'
            page(s['url'], s['name'], 'grid-page', f'<div class="grid" data-kind="photos">\n{cells}</div>')
    about = ''; icons = {'[flat]': ('about-04', '平面 Flat'), '[non-flat]': ('about-03', '非平面 Non-flat')}
    for block in re.split(r'\n(?=\[)', read(CONTENT/'about.txt')):
        head, *lines = block.splitlines(); ic, alt = icons[head.strip()]
        ps = ''
        for l in lines:
            if l.strip(): a, _, b = l.partition(' - '); ps += f'<p><b>{esc(a)}</b> - {esc(b)}</p>'
        about += f'<section>{img("{up}assets/images/" + ic + ".png", DESIGN/"images"/(ic + ".png"), alt, False)}<div>{ps}</div></section>'
    page('about', 'about', 'about', about, left=False, before='<div class="about-title"><img src="../assets/images/about-02.png" width="847" height="40" alt="关于 About"></div>')
    m = esc(settings['email'])
    page('contact', 'contact', 'contact', f'<img src="../assets/images/contact-01.png" width="520" height="40" alt="联系 Contact"><p><a href="mailto:{m}">Email - {m}</a></p>', left=False)
    for old, new in REDIRECTS.items():
        f = OUT/old/'index.html'; f.parent.mkdir(parents=True, exist_ok=True); t = '../' * len(old.split('/')) + new + '/'
        f.write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>{esc(SITE)}</title><link rel="canonical" href="{URL}/{new}/"><meta http-equiv="refresh" content="0;url={t}"><a href="{t}">{esc(SITE)}</a>', encoding='utf-8')
    (OUT/'404.html').write_text(f'<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>404 – {esc(SITE)}</title><body style="font:16px/1.8 sans-serif;text-align:center;padding:20vh 20px;color:#444"><p>找不到这个页面<br>This page could not be found.</p><p><a href="/">{esc(SITE)}</a></p>', encoding='utf-8')
    (OUT/'.nojekyll').write_text('')
    # tells GitHub Pages which domain this site uses; without it the domain disconnects
    (OUT/'CNAME').write_text(URL.split('://')[-1])
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{URL}/{u + "/" if u else ""}</loc></url>' for u in written) + '</urlset>\n', encoding='utf-8')
    print(f'Done: {len(written)} pages in {OUT}')

if __name__ == '__main__': main()
