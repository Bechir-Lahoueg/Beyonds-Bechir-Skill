"""Build projects/<slug>/short.html = engine/beyond-engine.html with projects/<slug>/shots.js injected.

The engine is one ES module; injecting the project's code into it (instead of importing it) keeps every engine
function and constant in scope, so a project only writes what is new: its shot list, its few extra sets, its
per-shot camera and pose, and its sound cues.

Usage: python tools/build_page.py <slug>
"""
import os, re, sys
from common import ENGINE, project_dir

MARK = '/*@@PROJECT@@*/'
REQUIRED = [r'\bconst PROJECT\s*=', r'\bconst SHOTS\s*=', r'\bfunction buildShort\s*\(', r'\bfunction applyShot\s*\(', r'\bfunction renderAudioBed\s*\(']


def build(slug):
    d = project_dir(slug)
    src = os.path.join(d, 'shots.js')
    if not os.path.exists(src):
        sys.exit(f'projects/{slug}/shots.js is missing: write it first (see .claude/skills/beyond-produce/reference/shots-js.md).')
    code = open(src, encoding='utf-8').read()
    missing = [p for p in REQUIRED if not re.search(p, code)]
    if missing:
        sys.exit('shots.js must define: ' + ', '.join(p.replace('\\b', '').replace('\\s*', ' ').replace('\\(', '(') for p in missing))
    if '</script' in code.lower():
        sys.exit('shots.js must not contain a closing script tag.')
    eng = open(ENGINE, encoding='utf-8').read()
    if eng.count(MARK) != 1:
        sys.exit('engine/beyond-engine.html has lost its project marker ' + MARK)
    out = os.path.join(d, 'short.html')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(eng.replace(MARK, code))
    print('built', os.path.relpath(out), f'({len(code.splitlines())} project lines)')
    return out


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(sys.argv[1])
