"""Final edit: join the rendered shots, burn in captions, mix narration over music and effects, export and verify.

Reads   projects/<slug>/out/shot_XX.mp4, out/audio_bed.wav, out/timeline.json   (from tools/render_shots.py)
        projects/<slug>/narration.json                                         (from /beyond-script)
        projects/<slug>/vo/line_N.mp3 + vo/timing.json                         (optional, from tools/voiceover.py)
Writes  projects/<slug>/out/captions.ass and projects/<slug>/<slug>.mp4, then runs tools/verify.py on it.

  * cross-fades of xf seconds at each shot start (transition = the shot's `tin`: fade, fadeblack, ...)
  * captions: 2-3 words at a time, *keywords* in amber, timed to the real voice when vo/timing.json exists
  * the voice is placed at each line's start; music and effects duck under it (sidechain); loudness -14 LUFS
  * H.264 on NVENC (falls back to libx264 if the GPU encoder is unavailable), AAC 192k stereo, +faststart

Re-running this never re-renders anything: about 30-40 s.
Usage: python tools/assemble.py <slug> [--no-voice] [--out name.mp4]
"""
import argparse, os, re, subprocess, sys
from common import ffmpeg, load_json, project_dir, run, save_json

AMBER, AMBER_EDGE = '&H3DBEFF&', '&H0A1A30&'   # ASS colours are BGR: #FFBE3D-ish amber, dark brown edge


def ts(t):
    t = max(0.0, t)
    return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


def chunks(text, n=3):
    out, cur = [], []
    for w in text.split():
        cur.append(w)
        if len(cur) >= n or re.search(r'[.,:;…?!]$', w.strip('*')):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def ass_words(ws):
    res = []
    for w in ws:
        m = re.fullmatch(r'\*(.+?)\*([.,:;…?!\'’s]*)', w)
        if m:
            res.append('{\\c%s\\3c%s}' % (AMBER, AMBER_EDGE) + m.group(1).upper() + '{\\c&HFFFFFF&\\3c&H000000&}' + m.group(2).upper())
        else:
            res.append(w.replace('*', '').upper())
    return ' '.join(res)


def captions(lines, path, style):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{style.get('font', 'Arial Black')},{style.get('size', 76)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,6,3,2,90,90,{style.get('margin_v', 500)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for (t0, t1, text) in lines:
        cs = chunks(text)
        weights = [sum(len(w.strip('*')) + 2 for w in c) for c in cs]
        tot, acc = sum(weights), t0
        for c, wgt in zip(cs, weights):
            d = (t1 - t0) * wgt / tot
            ev.append(f'Dialogue: 0,{ts(acc)},{ts(acc + d - 0.02)},Cap,,0,0,0,,{{\\fad(60,40)}}{ass_words(c)}')
            acc += d
    with open(path, 'w', encoding='utf-8') as f:
        f.write(head + '\n'.join(ev) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slug')
    ap.add_argument('--no-voice', action='store_true', help='ignore vo/ and time captions to the script')
    ap.add_argument('--out')
    a = ap.parse_args()
    d = project_dir(a.slug)
    out = os.path.join(d, 'out')
    tl = load_json(os.path.join(out, 'timeline.json'))
    if not tl:
        sys.exit('out/timeline.json missing: render first with python tools/render_shots.py ' + a.slug)
    shots, xf, total, fps = tl['shots'], tl['xf'], tl['total'], tl['fps']
    for s in shots:
        if not os.path.exists(os.path.join(out, f"shot_{s['id']}.mp4")):
            sys.exit(f"out/shot_{s['id']}.mp4 missing: python tools/render_shots.py {a.slug} --only {s['id']}")
    nar = load_json(os.path.join(d, 'narration.json'), {'lines': []})
    nl = nar['lines']
    vo = [os.path.join(d, 'vo', f'line_{i + 1}.mp3') for i in range(len(nl))]
    dur = load_json(os.path.join(d, 'vo', 'timing.json'))
    have_vo = bool(nl) and not a.no_voice and all(os.path.exists(p) for p in vo) and dur and len(dur) == len(nl)
    lines = [(l['start'], l['start'] + dur[i] if have_vo else l['end'], l['text']) for i, l in enumerate(nl)]
    captions(lines, os.path.join(out, 'captions.ass'), nar.get('captions', {}))

    cmd = [ffmpeg(), '-y', '-hide_banner']
    for s in shots:
        cmd += ['-i', f"shot_{s['id']}.mp4"]
    cmd += ['-i', 'audio_bed.wav']
    if have_vo:
        for p in vo:
            cmd += ['-i', p]
    f, prev = [], '0:v'
    for k in range(1, len(shots)):
        f.append(f"[{prev}][{k}:v]xfade=transition={shots[k].get('tin') or 'fade'}:duration={xf}:offset={shots[k]['start']:.3f}[v{k}]")
        prev = f'v{k}'
    fo = total - 1.4
    f.append(f'[{prev}]fade=t=in:st=0:d=0.4,fade=t=out:st={fo:.2f}:d=1.4,ass=captions.ass,format=yuv420p[vout]')
    bed = len(shots)
    if have_vo:
        labs = []
        for i, (t0, _, _) in enumerate(lines):
            ms = int(t0 * 1000)
            f.append(f'[{bed + 1 + i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad[vo{i}]')
            labs.append(f'[vo{i}]')
        f.append(''.join(labs) + f'amix=inputs={len(labs)}:normalize=0,atrim=0:{total},asplit=2[vox][vok]')
        f.append(f'[{bed}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.8[bedr]')
        f.append('[bedr][vok]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=400[duck]')
        f.append(f'[duck][vox]amix=inputs=2:normalize=0,afade=t=out:st={fo:.2f}:d=1.4,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[aout]')
    else:
        f.append(f'[{bed}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},afade=t=out:st={fo:.2f}:d=1.4,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[aout]')
    final = os.path.abspath(os.path.join(d, a.out or f'{a.slug}.mp4'))
    tail = ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{total}', '-movflags', '+faststart', final]
    common = ['-filter_complex', ';'.join(f), '-map', '[vout]', '-map', '[aout]', '-pix_fmt', 'yuv420p', '-r', str(fps), '-g', str(2 * fps)]
    nvenc = ['-c:v', 'h264_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '14M', '-maxrate', '24M', '-bufsize', '30M', '-profile:v', 'high']
    x264 = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-profile:v', 'high']
    cwd = os.getcwd()
    os.chdir(out)
    try:
        r = run(cmd + common + nvenc + tail, check=False)
        encoder = 'h264_nvenc (NVIDIA GPU)'
        if r.returncode:
            print('NVENC unavailable, encoding on the CPU with libx264:', r.stderr.strip().splitlines()[-1:] or '')
            run(cmd + common + x264 + tail)
            encoder = 'libx264 (CPU)'
    finally:
        os.chdir(cwd)
    print('encoder:', encoder)
    save_json(os.path.join(out, 'assemble_report.json'), {'file': os.path.basename(final), 'encoder': encoder, 'narration_audio': bool(have_vo),
                                                         'lines': [{'start': l[0], 'end': round(l[1], 3)} for l in lines]})
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify.py'), a.slug, final])
    sys.exit(r.returncode)


if __name__ == '__main__':
    main()
