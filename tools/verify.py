"""Verify a finished Short: format, duration, frame rate, audio/video sync, loudness, and (with a voice) where each
narration line actually starts. Writes projects/<slug>/out/verify.json and a contact sheet; exits 1 on a failed check.

Usage: python tools/verify.py <slug> [file.mp4]
"""
import array, json, math, os, sys
from common import ffmpeg, ffprobe, load_json, project_dir, run, save_json


def onsets(path, starts):
    """Where speech starts near each planned line start: first 50 ms window, in the voice band, 2.5x louder than before."""
    import subprocess
    raw = subprocess.run([ffmpeg(), '-v', 'error', '-i', path, '-ac', '1', '-ar', '8000', '-af', 'highpass=f=300,lowpass=f=3400', '-f', 's16le', '-'],
                         capture_output=True).stdout
    a = array.array('h')
    a.frombytes(raw[: len(raw) // 2 * 2])
    win = 400  # 50 ms
    rms = [math.sqrt(sum(x * x for x in a[i:i + win]) / win) for i in range(0, len(a) - win, win)]
    res = []
    for s in starts:
        k0 = int(s / 0.05)
        pre = sorted(rms[max(0, k0 - 12):max(1, k0 - 2)]) or [0]
        base = pre[len(pre) // 2] + 1
        on = next((k for k in range(max(0, k0 - 6), min(len(rms), k0 + 20)) if rms[k] > 2.5 * base), None)
        res.append(None if on is None else round(on * 0.05, 2))
    return res


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    d = project_dir(slug)
    path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(d, f'{slug}.mp4')
    if not os.path.exists(path):
        sys.exit(f'{path} does not exist: nothing was exported.')
    tl = load_json(os.path.join(d, 'out', 'timeline.json'), {})
    want_w, want_h, fps, total = tl.get('width', 1080), tl.get('height', 1920), tl.get('fps', 24), tl.get('total')
    p = json.loads(run([ffprobe(), '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration,channels,sample_rate:format=duration,size',
                        '-of', 'json', path], quiet=True).stdout)
    v = next((s for s in p['streams'] if s['codec_type'] == 'video'), {})
    au = next((s for s in p['streams'] if s['codec_type'] == 'audio'), {})
    vd, ad = float(v.get('duration', 0)), float(au.get('duration', 0))
    num, den = (v.get('r_frame_rate', '0/1').split('/') + ['1'])[:2]
    checks = {
        'video H.264': v.get('codec_name') == 'h264',
        f'{want_w}x{want_h}': (v.get('width'), v.get('height')) == (want_w, want_h),
        f'{fps} fps': abs(int(num) / int(den) - fps) < 1e-6,
        'duration matches timeline': total is None or abs(vd - total) <= 1.0 / fps + 1e-3,
        'audio AAC stereo 48 kHz': au.get('codec_name') == 'aac' and au.get('channels') == 2 and au.get('sample_rate') == '48000',
        'audio length = video length': abs(vd - ad) <= 0.05,
        '45-60 s Short': 44.5 <= vd <= 60.5,
    }
    r = run([ffmpeg(), '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], quiet=True)
    lufs = peak = None
    for line in r.stderr.splitlines()[::-1]:
        s = line.strip()
        if lufs is None and s.startswith('I:') and 'LUFS' in s:
            lufs = float(s.split()[1])
        if peak is None and s.startswith('Peak:'):
            peak = float(s.split()[1])
    checks['loudness -17..-13 LUFS'] = lufs is not None and -17 <= lufs <= -13
    checks['true peak <= -1 dBTP'] = peak is not None and peak <= -1.0
    rep = {'file': os.path.basename(path), 'size_mb': round(int(p['format']['size']) / 1048576, 1), 'width': v.get('width'), 'height': v.get('height'),
           'fps': f'{num}/{den}', 'frames': v.get('nb_frames'), 'video_s': vd, 'audio_s': ad, 'lufs': lufs, 'true_peak_db': peak}
    ar = load_json(os.path.join(d, 'out', 'assemble_report.json'), {})
    if ar.get('narration_audio'):
        starts = [l['start'] for l in ar['lines']]
        got = onsets(path, starts)
        rep['voice_onsets'] = [{'planned': s, 'measured': g} for s, g in zip(starts, got)]
        checks['voice starts within 0.3 s of plan'] = all(g is not None and -0.3 <= g - s <= 0.3 for s, g in zip(starts, got))
    sheet = os.path.join(d, 'out', 'sheet_final.png')
    n = int(v.get('nb_frames') or 0)
    picks = '+'.join(f'eq(n\\,{int(n * (k + 0.5) / 8)})' for k in range(8))
    run([ffmpeg(), '-v', 'error', '-y', '-i', path, '-vf', f"select='{picks}',scale=270:480,tile=4x2", '-frames:v', '1', '-fps_mode', 'passthrough', sheet], check=False, quiet=True)
    rep['checks'] = checks
    rep['passed'] = all(checks.values())
    save_json(os.path.join(d, 'out', 'verify.json'), rep)
    for k, ok in checks.items():
        print(('PASS ' if ok else 'FAIL ') + k)
    print(f"{rep['width']}x{rep['height']} {rep['fps']} fps, {vd:.2f} s video / {ad:.2f} s audio, {lufs} LUFS, peak {peak} dB, {rep['size_mb']} MB")
    if 'voice_onsets' in rep:
        print('voice onsets:', ', '.join(f"{o['planned']}->{o['measured']}" for o in rep['voice_onsets']))
    print('contact sheet:', os.path.relpath(sheet))
    print('VERIFIED' if rep['passed'] else 'NOT VERIFIED: fix the failed checks before calling it exported')
    sys.exit(0 if rep['passed'] else 1)


if __name__ == '__main__':
    main()
