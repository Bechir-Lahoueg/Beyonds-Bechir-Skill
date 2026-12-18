"""Project scaffolding and the production gate.

  python tools/project.py new "<subject>" [--slug my-slug]   create projects/<slug>/ from the beyond-script templates
                                                             (never overwrites a file that already exists)
  python tools/project.py check <slug>                       is the script/storyboard ready for 3D production?
  python tools/project.py list                               projects and how far each one got
"""
import argparse, json, os, re, shutil, sys, unicodedata
from common import PROJECTS, ROOT, load_json

TEMPLATES = os.path.join(ROOT, '.claude', 'skills', 'beyond-script', 'templates')
DOCS = ['research.md', 'script.md', 'storyboard.md', 'production-plan.md']
WPS_MAX = 2.9   # documentary narration: ~2.3-2.6 words/s; above 2.9 the voice will not fit the window


def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    s = re.sub(r"['’]", '', s.lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60] or 'untitled'


def cmd_new(a):
    slug = a.slug or slugify(a.subject)
    d = os.path.join(PROJECTS, slug)
    os.makedirs(d, exist_ok=True)
    made, kept = [], []
    for f in DOCS + ['narration.json']:
        dst = os.path.join(d, f)
        if os.path.exists(dst):
            kept.append(f)
            continue
        text = open(os.path.join(TEMPLATES, f), encoding='utf-8').read().replace('{{SUBJECT}}', a.subject).replace('{{SLUG}}', slug)
        open(dst, 'w', encoding='utf-8', newline='\n').write(text)
        made.append(f)
    print('project:', os.path.relpath(d, ROOT))
    if made:
        print('created from templates:', ', '.join(made))
    if kept:
        print('already there, left untouched (read them before changing):', ', '.join(kept))
    print(slug)


def problems(slug):
    d = os.path.join(PROJECTS, slug)
    if not os.path.isdir(d):
        return [f'projects/{slug} does not exist']
    out = []
    for f in DOCS:
        p = os.path.join(d, f)
        if not os.path.exists(p):
            out.append(f'{f} missing')
            continue
        t = open(p, encoding='utf-8').read()
        left = sorted(set(re.findall(r'\{\{[^}]*\}\}', t)))
        if left:
            out.append(f'{f} still has template placeholders: ' + ', '.join(left[:6]))
        if re.search(r'\bTODO\b', t):
            out.append(f'{f} has a TODO')
    try:
        nar = load_json(os.path.join(d, 'narration.json'))
    except json.JSONDecodeError as e:
        return out + [f'narration.json is not valid JSON: {e}']
    if not nar or not nar.get('lines'):
        return out + ['narration.json has no lines']
    lines = nar['lines']
    prev_end = -1
    for i, l in enumerate(lines, 1):
        for k in ('shot', 'start', 'end', 'text'):
            if k not in l:
                out.append(f'narration line {i} has no "{k}"')
        if not all(k in l for k in ('start', 'end', 'text')):
            continue
        if '{{' in l['text']:
            out.append(f'narration line {i} is still a placeholder')
        if l['start'] < prev_end:
            out.append(f'narration line {i} starts before line {i - 1} ends')
        words = len(re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?", l.get('say') or l['text']))
        span = l['end'] - l['start']
        if span <= 0 or words / span > WPS_MAX:
            out.append(f'narration line {i}: {words} words in {span:.1f} s is too fast (max {WPS_MAX} words/s)')
        prev_end = l['end']
    end = lines[-1].get('end', 0)
    plan = os.path.join(d, 'production-plan.md')
    override = os.path.exists(plan) and 'duration-override:' in open(plan, encoding='utf-8').read()
    if not 40 <= end <= 60 and not override:
        out.append(f'narration ends at {end:.1f} s; a Short is 45-60 s (write "duration-override: <reason>" in production-plan.md to allow it)')
    sb = os.path.join(d, 'storyboard.md')
    if os.path.exists(sb):
        shots_sb = set(re.findall(r'^##+\s*Shot\s+(\d+)', open(sb, encoding='utf-8').read(), re.M))
        shots_nar = {str(int(l['shot'])) for l in lines if str(l.get('shot', '')).isdigit()}
        if shots_sb and not shots_nar <= {str(int(s)) for s in shots_sb}:
            out.append('narration.json names shots the storyboard does not have: ' + ', '.join(sorted(shots_nar - {str(int(s)) for s in shots_sb})))
    return out


def cmd_check(a):
    p = problems(a.slug)
    if p:
        print('NOT READY for 3D production:')
        for x in p:
            print(' -', x)
        sys.exit(1)
    print(f'READY: projects/{a.slug} has research, script, storyboard, production plan and timed narration.')


def cmd_list(a):
    if not os.path.isdir(PROJECTS):
        return
    for s in sorted(os.listdir(PROJECTS)):
        d = os.path.join(PROJECTS, s)
        if not os.path.isdir(d):
            continue
        stage = 'script' if not problems(s) else 'drafting'
        if os.path.exists(os.path.join(d, 'shots.js')):
            stage = 'shots written'
        if os.path.exists(os.path.join(d, 'out', 'done.json')):
            stage = 'rendered'
        v = load_json(os.path.join(d, 'out', 'verify.json'), {})
        if v.get('passed'):
            stage = f"exported + verified ({v['file']})"
        print(f'{s:45s} {stage}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    n = sp.add_parser('new'); n.add_argument('subject'); n.add_argument('--slug'); n.set_defaults(fn=cmd_new)
    c = sp.add_parser('check'); c.add_argument('slug'); c.set_defaults(fn=cmd_check)
    l = sp.add_parser('list'); l.set_defaults(fn=cmd_list)
    a = ap.parse_args()
    a.fn(a)
