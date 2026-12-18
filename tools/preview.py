"""Contact sheet of the rendered shots (two frames per shot: its first quarter-second and its middle) to inspect before the edit.

Usage: python tools/preview.py <slug> [--only 03,05]   ->  projects/<slug>/out/sheet_shots.png
"""
import argparse, os
from common import ffmpeg, load_json, out_dir, run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slug')
    ap.add_argument('--only')
    a = ap.parse_args()
    out = out_dir(a.slug)
    tl = load_json(os.path.join(out, 'timeline.json'))
    fps = tl['fps'] if tl else 24
    mids = {s['id']: int(s['dur'] * fps / 2) for s in tl['shots']} if tl else {}
    ids = [s['id'] for s in tl['shots']] if tl else sorted(f[5:7] for f in os.listdir(out) if f.startswith('shot_') and f.endswith('.mp4'))
    if a.only:
        ids = [i for i in ids if i in a.only.split(',')]
    tiles = []
    for i in ids:
        src = os.path.join(out, f'shot_{i}.mp4')
        if not os.path.exists(src):
            continue
        t = os.path.join(out, f'_tile_{i}.png')
        run([ffmpeg(), '-v', 'error', '-y', '-i', src, '-vf', f"select='eq(n\\,6)+eq(n\\,{mids.get(i, 96)})',scale=216:384,tile=1x2",
             '-frames:v', '1', '-fps_mode', 'passthrough', t], quiet=True, check=False)
        if os.path.exists(t):
            tiles.append(t)
    if not tiles:
        raise SystemExit('no rendered shots in ' + out)
    sheet = os.path.join(out, 'sheet_shots.png')
    cmd = [ffmpeg(), '-v', 'error', '-y']
    for t in tiles:
        cmd += ['-i', t]
    cmd += ['-filter_complex', ''.join(f'[{k}:v]' for k in range(len(tiles))) + f'hstack=inputs={len(tiles)}' if len(tiles) > 1 else 'null', sheet]
    run(cmd, quiet=True)
    for t in tiles:
        os.remove(t)
    print('contact sheet (top: start of each shot, bottom: its middle):', os.path.relpath(sheet))


if __name__ == '__main__':
    main()
