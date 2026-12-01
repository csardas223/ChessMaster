#!/usr/bin/env python3
"""Art for the Brilliant Move Hunt (3eP9gACPu-E, "Chess, But It's BIG NEWS"). Inputs are the video's own YouTube stills,
kept in research/ref/3eP9gACPu-E/ (i.ytimg.com/vi/3eP9gACPu-E/maxresdefault.jpg, maxres1-3.jpg).
  - assets/modes/3eP9gACPu-E/thumb.jpg        the video's YouTube thumbnail (maxresdefault), 640x360
  - assets/modes/3eP9gACPu-E/brilliant-big.svg the big "!!" disc that pops over the board in still maxres1 (Chess.com's
                                              Brilliant icon as the video shows it), traced as flat shapes; colours and
                                              sizes measured from that frame (disc 419 px, bars 62->54 px x 172 px + 11 px
                                              dark base, dots 59 px)
  - assets/lobby/featured-3eP9gACPu-E[-f1|-f2][-640].jpg  lobby hero: maxresdefault, then maxres2 (game 2) and maxres3
  python3 tools/bmh_art.py   (needs Pillow)"""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, 'research/ref/3eP9gACPu-E')
MODE = os.path.join(ROOT, 'assets/modes/3eP9gACPu-E')
LOBBY = os.path.join(ROOT, 'assets/lobby')


def svg():
    D, W = '#1b6b50', '#ffffff'

    def bar(dx, dy, col):
        pts = [(132, 78), (182, 78), (178, 238), (136, 238)]
        return '<polygon points="%s" fill="%s" stroke="%s" stroke-width="12" stroke-linejoin="round"/>' % (
            ' '.join('%d,%d' % (x + dx, y + dy) for x, y in pts), col, col)

    def dot(dx, h, col):
        return '<rect x="%d" y="278" width="59" height="%d" rx="8" fill="%s"/>' % (128 + dx, h, col)
    body = [bar(0, 11, D), bar(105, 11, D), dot(0, 70, D), dot(105, 70, D), bar(0, 0, W), bar(105, 0, W), dot(0, 59, W), dot(105, 59, W)]
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 420" width="420" height="420">\n'
            '  <!-- The "!!" Brilliant disc as it pops over the board in "Chess, But It\'s BIG NEWS" (3eP9gACPu-E), YouTube still\n'
            '       maxres1 (the Chess.com Brilliant move icon, (c) Chess.com). Traced as flat shapes from that frame: disc 419 px,\n'
            '       bars 62 px wide at the top tapering to 54 px, 172 px tall with an 11 px dark base, dots 59 x 59 px; colours\n'
            '       sampled from the frame (#33d4a2 disc, #1b6b50 base). Made by tools/bmh_art.py. -->\n'
            '  <circle cx="210" cy="210" r="209.5" fill="#33d4a2"/>\n  ' + '\n  '.join(body) + '\n</svg>\n')


def main():
    os.makedirs(MODE, exist_ok=True)
    key = Image.open(os.path.join(REF, 'maxresdefault.jpg')).convert('RGB')
    key.resize((640, 360), Image.LANCZOS).save(os.path.join(MODE, 'thumb.jpg'), quality=88)
    key.save(os.path.join(LOBBY, 'featured-3eP9gACPu-E.jpg'), quality=88)
    key.resize((640, 360), Image.LANCZOS).save(os.path.join(LOBBY, 'featured-3eP9gACPu-E-640.jpg'), quality=86)
    for i, n in ((1, 'maxres2.jpg'), (2, 'maxres3.jpg')):
        f = Image.open(os.path.join(REF, n)).convert('RGB')
        f.save(os.path.join(LOBBY, 'featured-3eP9gACPu-E-f%d.jpg' % i), quality=86)
        f.resize((640, 360), Image.LANCZOS).save(os.path.join(LOBBY, 'featured-3eP9gACPu-E-f%d-640.jpg' % i), quality=84)
    open(os.path.join(MODE, 'brilliant-big.svg'), 'w').write(svg())


if __name__ == '__main__':
    main()
