"""Alfil and Sergeant art (videos q7wjyqzIcSA "How Much is an Alfil Worth?" and q5YUvZH0_60 "How Much is a Sergeant Worth?"):
Chess.com's own variant piece art, the drawings both Shorts show (YouTube stills maxresdefault / maxres1 / maxres2).

Same method as tools/sov_art.py and the m-art fairy pieces (assets/img/fairy/source.notes): the inline SVG templates
`[Ye.<Name>]` of Chess.com's variants client, current (4th) theme block, ___COLORCODE___ = #f9f9f9 (white) / #42413f (black),
wrapped in <svg viewBox="0 0 180 180"> and rendered 512x512 transparent in headless Chromium.

    python3 tools/short_art.py [--js path/to/variants.js]      (the script needs a browser User-Agent to download the JS)
(c) Chess.com, copied because the videos show it (owner decision 2026-11-26); LICENSES.md rows."""
import argparse, asyncio, os, re, urllib.request

URL = 'https://www.chess.com/r2/client-packages/variants/2026.11.4/variants.js'
WANT = {'Alfil': 'alfil', 'Sergeant': 'sergeant'}
COL = {'w': '#f9f9f9', 'b': '#42413f'}
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'img', 'fairy')


def templates(src):
    ms = list(re.finditer(r"\[Ye\.(\w+)\]:'((?:\\'|[^'])*)'", src))
    per = len(ms) // 4                       # four theme blocks of the same keys; the last one is the current theme
    cur = ms[3 * per:]
    return {m.group(1): m.group(2).replace("\\'", "'") for m in cur if m.group(1) in WANT}


async def render(jobs):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 512, 'height': 512})
        for fn, svg in jobs:
            await pg.set_content('<html><body style="margin:0;background:transparent">' + svg + '</body></html>')
            await pg.screenshot(path=fn, omit_background=True, clip={'x': 0, 'y': 0, 'width': 512, 'height': 512})
        await b.close()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--js'); a = ap.parse_args()
    if a.js:
        src = open(a.js, encoding='utf8', errors='ignore').read()
    else:
        req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
        src = urllib.request.urlopen(req, timeout=60).read().decode('utf8', 'ignore')
    t = templates(src)
    missing = [k for k in WANT if k not in t]
    if missing: raise SystemExit('missing templates: %s' % missing)
    jobs = []
    for name, base in WANT.items():
        for c, cc in COL.items():
            svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180" width="512" height="512">' + t[name].replace('___COLORCODE___', cc) + '</svg>'
            jobs.append((os.path.join(OUT, '%s_%s.png' % (base, c)), svg))
    asyncio.run(render(jobs))
    for fn, _ in jobs: print('wrote', os.path.normpath(fn))


if __name__ == '__main__':
    main()
