#!/usr/bin/env python3
"""NEW tag on link previews (owner 2026-11-28: "when I send a link of that mode and it's the new mode of the day, put that
tag in the corner of the image of the embed, but remove it once it's not the new mode").

The new mode is the one pinned as FEATURED in js/lobby/hype.js (the newest video's mode). This script:
  1. reads FEATURED.id from js/lobby/hype.js (FEATURED = null -> no mode is new);
  2. takes that mode's normal embed image (what tools/build-share.mjs uses: assets/modes/<id>/thumb.jpg, else the
     video's YouTube maxres/hq thumbnail), and composites the owner's NEW tag (assets/ui/new-tag.png, recreated from
     the owner's badge; vector master assets/ui/new-tag.svg) into its TOP-LEFT corner at the same pixel size;
  3. writes it as assets/og/new/<id>-new-<hash8>.jpg (a new file name whenever the picture changes, so Discord,
     iMessage, WhatsApp ... fetch it fresh) and deletes every other file in assets/og/new/ (the previous new mode is
     untagged: its share page goes back to its normal image);
  4. records {id, image} in data/new_embed.json and re-runs tools/build-share.mjs, which points only that mode's share
     page (play/<slug>/index.html) og:image / twitter:image at the tagged file. build-share ignores the record when it
     does not match FEATURED any more, so a stale tag can never stay on an old mode.

Run it every time FEATURED changes (MAINTAINER.md, templates/new-mode checklist). test/new-tag-embed.test.mjs fails
when it was forgotten.
  python3 tools/new_tag_embeds.py [--no-share] [--corner tl|tr|bl|br]   (needs Pillow)"""
import argparse, hashlib, io, json, os, re, subprocess, sys, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = 'assets/og/new'
RECORD = 'data/new_embed.json'
TAG = 'assets/ui/new-tag.png'
TAG_W = 0.25      # tag width as a share of the image width (160 px on the 640 px thumbs)
MARGIN = 0.025    # gap to the image edges (16 px on 640)


def featured_id():
    src = open(os.path.join(ROOT, 'js/lobby/hype.js'), encoding='utf8').read()
    m = re.search(r"var FEATURED = (null|\{\s*id:\s*'([^']+)')", src)
    if not m:
        sys.exit('new_tag_embeds: could not find "var FEATURED = {" in js/lobby/hype.js')
    return m.group(2)  # None for FEATURED = null


def base_image(fid):
    """the image build-share.mjs would use for this mode (local thumb first, then YouTube)"""
    local = os.path.join(ROOT, 'assets/modes', fid, 'thumb.jpg')
    if os.path.exists(local):
        return Image.open(local).convert('RGB'), 'assets/modes/%s/thumb.jpg' % fid
    yt = json.load(open(os.path.join(ROOT, 'tools/share_ytimg.json'))).get('maxres', [])
    for name in (['maxresdefault'] if fid in yt else []) + ['hqdefault']:
        url = 'https://i.ytimg.com/vi/%s/%s.jpg' % (fid, name)
        try:
            data = urllib.request.urlopen(url, timeout=20).read()
            return Image.open(io.BytesIO(data)).convert('RGB'), url
        except Exception as e:  # noqa: BLE001 (network is optional; report and stop below)
            print('new_tag_embeds: %s: %s' % (url, e))
    sys.exit('new_tag_embeds: no embed image for %s (no assets/modes/%s/thumb.jpg and YouTube unreachable)' % (fid, fid))


def tag_image(img, corner):
    W, H = img.size
    tag = Image.open(os.path.join(ROOT, TAG)).convert('RGBA')
    tw = round(W * TAG_W); th = round(tag.height * tw / tag.width)
    tag = tag.resize((tw, th), Image.LANCZOS)
    m = round(W * MARGIN)
    x = m if corner[1] == 'l' else W - m - tw
    y = m if corner[0] == 't' else H - m - th
    out = img.convert('RGBA'); out.alpha_composite(tag, (x, y))
    return out.convert('RGB')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-share', action='store_true', help='do not re-run tools/build-share.mjs')
    ap.add_argument('--corner', default='tl', choices=['tl', 'tr', 'bl', 'br'],
                    help='tl (default, every new mode the same corner; the video thumbnails put their key art right)')
    a = ap.parse_args()
    out_dir = os.path.join(ROOT, OUT_DIR); os.makedirs(out_dir, exist_ok=True)
    fid = featured_id()
    keep = None
    if fid:
        img, src = base_image(fid)
        tagged = tag_image(img, a.corner)
        buf = io.BytesIO(); tagged.save(buf, 'JPEG', quality=90, optimize=True, progressive=True)
        name = '%s-new-%s.jpg' % (fid, hashlib.sha1(buf.getvalue()).hexdigest()[:8])
        keep = name
        path = os.path.join(out_dir, name)
        if not os.path.exists(path):
            open(path, 'wb').write(buf.getvalue())
        rec = {'note': 'written by tools/new_tag_embeds.py: the FEATURED (new) mode\'s link-preview image with the NEW tag; '
                       'tools/build-share.mjs uses it for that mode only, and only while it is still FEATURED',
               'id': fid, 'image': OUT_DIR + '/' + name, 'base': src, 'size': list(tagged.size), 'corner': a.corner}
        print('new_tag_embeds: %s -> %s (%dx%d, from %s)' % (fid, rec['image'], tagged.size[0], tagged.size[1], src))
    else:
        rec = {'note': 'written by tools/new_tag_embeds.py: FEATURED is null, so no share page carries the NEW tag', 'id': None, 'image': None}
        print('new_tag_embeds: FEATURED is null; untagging every embed')
    for f in os.listdir(out_dir):
        if f != keep:
            os.remove(os.path.join(out_dir, f)); print('new_tag_embeds: removed old tagged embed %s/%s' % (OUT_DIR, f))
    with open(os.path.join(ROOT, RECORD), 'w') as fh:
        json.dump(rec, fh, indent=1); fh.write('\n')
    if not a.no_share:
        subprocess.run(['node', os.path.join(ROOT, 'tools/build-share.mjs')], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
