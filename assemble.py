"""Final edit for "The Pig That Was Hanged for Murder (France, 1386)".

Inputs (made by short-1386.html?auto=1, one file per shot so a failed edit never needs a re-render):
  out/shot_01.mp4 .. out/shot_08.mp4   1080x1920 H.264, 24 fps, each with a 0.5 s tail for the cross-fade
  out/audio_bed.wav                    music, ambience and effects, on the final timeline
  vo/line_1.mp3 .. vo/line_8.mp3       optional narration, one file per line (placed at the line's start time)

Output: pig-hanged-for-murder-1386.mp4 (H.264 on NVENC, AAC, 1080x1920, 24 fps), captions burned in.
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
FF = os.environ.get('FFMPEG', 'ffmpeg')
FP = os.environ.get('FFPROBE', 'ffprobe')
FPS, XF = 24, 0.5

SHOTS = [('01', 8.0), ('02', 7.5), ('03', 6.0), ('04', 9.0), ('05', 7.0), ('06', 9.5), ('07', 6.5), ('08', 6.0)]
# transition INTO each shot after the first
TRANS = ['fade', 'fade', 'fadeblack', 'fade', 'fadeblack', 'fade', 'fadeblack']
starts, a = [], 0.0
for _, d in SHOTS: starts.append(a); a += d
TOTAL = a

# narration: (start, end, text). *word* marks a highlighted keyword.
LINES = [
    (0.6, 6.0, 'In *1386*, in the Norman town of *Falaise*, a sow was *arrested*… for *murder*.'),
    (8.4, 15.2, 'She had attacked a *baby* *boy*, tearing at his *face* and *arms*. The child *died*.'),
    (15.9, 20.9, 'She was held in *custody*, just like a *human* *suspect*, to await *trial*.'),
    (21.9, 29.9, 'A *court* heard the case. Its *sentence*: *maim* her head and legs, as she had maimed the child… then *hang* her.'),
    (30.9, 37.0, "On execution day, they dressed her in a *man's* *clothes*, to die as a *person* would."),
    (37.65, 46.6, "In the town square, before a *crowd*, she was *hanged*. The hangman's fee: *ten* *sous*, *ten* *deniers*… and a new pair of *gloves*."),
    (47.4, 53.1, "The scene was *painted* inside Falaise's *Holy* *Trinity* church, where it survived for *centuries*."),
    (54.0, 58.4, 'In medieval France… even a *pig* could *hang* for *murder*.'),
]


def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def chunks(text):
    """Split a line into caption chunks of up to 3 words, breaking after punctuation."""
    words = text.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 3 or re.search(r'[.,:;…?!]$', w.strip('*')):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def ass_words(ws):
    res = []
    for w in ws:
        m = re.fullmatch(r'\*(.+?)\*([.,:;…?!]*)', w)
        if m:
            res.append(r'{\c&H3DBEFF&\3c&H0A1A30&}' + m.group(1).upper() + r'{\c&HFFFFFF&\3c&H000000&}' + m.group(2).upper())
        else:
            res.append(w.upper())
    return ' '.join(res)


def captions(lines, path):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,6,3,2,90,90,500,1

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


def run(cmd):
    print(' '.join(cmd[:6]), '...', flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        print(r.stderr[-4000:]); sys.exit(r.returncode)
    return r


def main():
    lines = LINES
    vo = [os.path.join(HERE, 'vo', f'line_{i + 1}.mp3') for i in range(len(LINES))]
    have_vo = all(os.path.exists(p) for p in vo)
    tim = os.path.join(HERE, 'vo', 'timing.json')
    if have_vo and os.path.exists(tim):  # real line lengths from the voice files: keep starts, use true ends for the captions
        dur = json.load(open(tim))
        lines = [(t0, t0 + dur[i], tx) for i, (t0, t1, tx) in enumerate(LINES)]
    os.chdir(OUT)
    captions(lines, 'captions.ass')

    cmd = [FF, '-y', '-hide_banner']
    for sid, _ in SHOTS: cmd += ['-i', f'shot_{sid}.mp4']
    cmd += ['-i', 'audio_bed.wav']
    if have_vo:
        for p in vo: cmd += ['-i', p]
    f = []
    prev = '0:v'
    for k in range(1, len(SHOTS)):
        lab = f'v{k}'
        f.append(f'[{prev}][{k}:v]xfade=transition={TRANS[k - 1]}:duration={XF}:offset={starts[k]:.3f}[{lab}]')
        prev = lab
    f.append(f'[{prev}]fade=t=in:st=0:d=0.4,fade=t=out:st={TOTAL - 1.4:.2f}:d=1.4,ass=captions.ass,format=yuv420p[vout]')
    bed = len(SHOTS)
    if have_vo:
        vlabs = []
        for i, (t0, _, _) in enumerate(lines):
            f.append(f'[{bed + 1 + i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(t0 * 1000)}|{int(t0 * 1000)},apad[vo{i}]')
            vlabs.append(f'[vo{i}]')
        f.append(''.join(vlabs) + f'amix=inputs={len(vlabs)}:normalize=0,atrim=0:{TOTAL},asplit=2[vox][vok]')
        f.append(f'[{bed}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.8[bedr]')
        f.append('[bedr][vok]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=400[duck]')
        f.append(f'[duck][vox]amix=inputs=2:normalize=0,afade=t=out:st={TOTAL - 1.4:.2f}:d=1.4,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[aout]')
    else:
        f.append(f'[{bed}:a]aresample=48000,atrim=0:{TOTAL},afade=t=out:st={TOTAL - 1.4:.2f}:d=1.4,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[aout]')
    cmd += ['-filter_complex', ';'.join(f), '-map', '[vout]', '-map', '[aout]',
            '-c:v', 'h264_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '14M', '-maxrate', '24M', '-bufsize', '30M',
            '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-g', '48',
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{TOTAL}', '-movflags', '+faststart',
            os.path.join(HERE, 'pig-hanged-for-murder-1386.mp4')]
    run(cmd)
    r = run([FP, '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels:format=duration,size',
             '-of', 'json', os.path.join(HERE, 'pig-hanged-for-murder-1386.mp4')])
    print(r.stdout)
    print('narration audio:', 'yes' if have_vo else 'no (captions timed to the script)')


if __name__ == '__main__':
    main()
