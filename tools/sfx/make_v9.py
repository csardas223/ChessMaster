"""Build the v9 per-mode sound sets (tools/sfx/modes_v9.py): the shared start's extra takes and the family / mode sets.
Usage (repo root): python3 tools/sfx/make_v9.py [name ...]   (no names: all; runs in parallel)
Each recipe goes through make_sfx.check (true peak, DC, edge fades) and is written as 160 kbps mp3 to modes_v9.OUT."""
import os, sys, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def build(n):
    import make_sfx as M
    from modes_v9 import RECIPES, OUT
    x = M.check('v9:' + n, RECIPES[n]())
    out = os.path.join(M.ROOT, OUT[n])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
        M.write_wav(f.name, x)
    # mp3 encoding can overshoot the true peak; back the gain off until the encoded file is <= -1.5 dBTP
    for gain in (0.0, -0.5, -1.0, -1.5, -2.0):
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f.name, '-af', 'volume=%.1fdB' % gain, '-c:a', 'libmp3lame', '-b:a', '160k',
                        '-map_metadata', '-1', out], check=True)
        r = subprocess.run(['ffmpeg', '-nostats', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
        if float([l for l in r.splitlines() if 'Peak:' in l][-1].split()[-2]) <= -1.55:
            break
    os.unlink(f.name)
    return M.REPORT[-1]


if __name__ == '__main__':
    from modes_v9 import RECIPES
    names = sys.argv[1:] or list(RECIPES)
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        rows = list(ex.map(build, names))
    print('%-26s %6s %7s %7s %7s' % ('sound', 'secs', 'dBTP', 'LUFS-M', 'LUFS-S'))
    for n, d_, tp, m, s_ in rows:
        print('%-26s %6.2f %7.1f %7.1f %7.1f' % (n, d_, tp, m, s_))
