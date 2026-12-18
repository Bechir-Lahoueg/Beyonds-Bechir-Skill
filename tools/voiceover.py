"""Generate the narration with ElevenLabs, one MP3 per line, and measure each line's real length.

Reads   projects/<slug>/narration.json   (lines[].text, optional lines[].say = what the voice reads, voice settings)
Writes  projects/<slug>/vo/line_N.mp3 and vo/timing.json (seconds per line), then checks every line fits before
        the next line starts and before its shot ends.

The API key is read from the ELEVENLABS_API_KEY environment variable and never printed or written anywhere.
Set it once (PowerShell):  setx ELEVENLABS_API_KEY "<your key>"   then open a new terminal / restart Claude.

Usage: python tools/voiceover.py <slug> [--voice <voice_id>] [--model eleven_multilingual_v2] [--lines 2,5] [--dry-run]
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.request
from common import load_json, media_duration, project_dir, save_json

GEORGE = 'JBFqnCBsd6RMkjVDRZzb'   # ElevenLabs premade "George": warm British storyteller (house voice)
API = 'https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128'


def spoken(line):
    """What the voice reads: 'say' if given (pronunciation spelled out), else the caption text without markup."""
    t = line.get('say') or line['text']
    return re.sub(r'\*([^*]+)\*', r'\1', t).replace('…', '...')


def tts(key, voice, model, text, prev, nxt, settings):
    body = {'text': text, 'model_id': model, 'voice_settings': settings}
    if prev:
        body['previous_text'] = prev
    if nxt:
        body['next_text'] = nxt
    req = urllib.request.Request(API.format(voice=voice), data=json.dumps(body).encode(), method='POST',
                                 headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            msg = e.read().decode('utf-8', 'replace')[:400]
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(2 + 3 * attempt)
                continue
            if e.code == 401:
                sys.exit('ElevenLabs rejected the API key (401). Check ELEVENLABS_API_KEY.')
            sys.exit(f'ElevenLabs error {e.code}: {msg}')


def check_fit(nar, dur, timeline):
    lines, warn = nar['lines'], []
    ends = {s['id']: s['start'] + s['dur'] for s in (timeline or {}).get('shots', [])}
    total = (timeline or {}).get('total')
    for i, ln in enumerate(lines):
        end = ln['start'] + dur[i]
        nxt = lines[i + 1]['start'] if i + 1 < len(lines) else (total or 1e9) - 0.6
        if end > nxt - 0.15:
            warn.append(f"line {i + 1} ends at {end:.2f}s, too close to {'the next line' if i + 1 < len(lines) else 'the end'} at {nxt:.2f}s")
        shot_end = ends.get(ln.get('shot'))
        if shot_end and end > shot_end + 0.6:
            warn.append(f"line {i + 1} runs {end - shot_end:.1f}s past the end of shot {ln['shot']}")
    return warn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slug')
    ap.add_argument('--voice')
    ap.add_argument('--model')
    ap.add_argument('--lines', help='only these line numbers (1-based), e.g. 2,5')
    ap.add_argument('--dry-run', action='store_true', help='print what would be sent; call nothing')
    a = ap.parse_args()
    d = project_dir(a.slug)
    nar = load_json(os.path.join(d, 'narration.json'))
    if not nar:
        sys.exit('projects/%s/narration.json is missing (made by /beyond-script).' % a.slug)
    v = nar.get('voice', {})
    voice = a.voice or v.get('voice_id') or GEORGE
    model = a.model or v.get('model') or 'eleven_multilingual_v2'
    settings = {'stability': 0.5, 'similarity_boost': 0.75, 'style': 0.15, 'use_speaker_boost': True, **v.get('settings', {})}
    texts = [spoken(l) for l in nar['lines']]
    pick = [int(x) for x in a.lines.split(',')] if a.lines else list(range(1, len(texts) + 1))
    chars = sum(len(texts[i - 1]) for i in pick)
    print(f'{len(pick)} line(s), {chars} characters, voice {voice}, model {model}')
    if a.dry_run:
        for i in pick:
            print(f'  {i}: {texts[i - 1]}')
        return
    key = os.environ.get('ELEVENLABS_API_KEY')
    if not key:
        print('ELEVENLABS_API_KEY is not set. Set it with: setx ELEVENLABS_API_KEY "<key>" and restart, '
              'or put recorded lines in vo/line_N.mp3.', file=sys.stderr)
        sys.exit(3)
    vo = os.path.join(d, 'vo')
    os.makedirs(vo, exist_ok=True)
    for i in pick:
        prev = texts[i - 2] if i > 1 else None
        nxt = texts[i] if i < len(texts) else None
        audio = tts(key, voice, model, texts[i - 1], prev, nxt, settings)
        open(os.path.join(vo, f'line_{i}.mp3'), 'wb').write(audio)
        print(f'  line {i}: {len(audio) // 1024} KB')
    dur = [round(media_duration(os.path.join(vo, f'line_{i}.mp3')), 3) for i in range(1, len(texts) + 1)
           if os.path.exists(os.path.join(vo, f'line_{i}.mp3'))]
    if len(dur) == len(texts):
        save_json(os.path.join(vo, 'timing.json'), dur)
        print('line lengths (s):', dur)
        tl = load_json(os.path.join(d, 'out', 'timeline.json'))
        for w in check_fit(nar, dur, tl):
            print('WARNING:', w)


if __name__ == '__main__':
    main()
