"""Validate the Claude Code skills in .claude/skills: frontmatter, names, descriptions, referenced files.

Usage: python tools/check_skills.py
"""
import os, re, sys
from common import ROOT

SK = os.path.join(ROOT, '.claude', 'skills')
bad = 0
for name in sorted(os.listdir(SK)):
    p = os.path.join(SK, name, 'SKILL.md')
    if not os.path.isfile(p):
        continue
    t = open(p, encoding='utf-8').read()
    m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
    errs = []
    if not m:
        errs.append('no YAML frontmatter')
    else:
        fm = dict(re.findall(r'^([a-z-]+):\s*(.*)$', m.group(1), re.M))
        if fm.get('name') != name:
            errs.append(f"name '{fm.get('name')}' does not match folder '{name}'")
        if not re.fullmatch(r'[a-z0-9-]{1,64}', fm.get('name', '')):
            errs.append('name must be lowercase letters, digits, hyphens (max 64)')
        d = fm.get('description', '')
        if not 50 <= len(d) <= 1024:
            errs.append(f'description length {len(d)} (50-1024)')
    for ref in set(re.findall(r'`((?:tools|engine|projects|reference|templates)/[^`*<>\s]+\.(?:py|md|html|json|js))`', t)):
        cand = [os.path.join(ROOT, ref), os.path.join(SK, name, ref)]
        if '<slug>' not in ref and not any(os.path.exists(c) for c in cand):
            errs.append('references missing file ' + ref)
    print(('OK   ' if not errs else 'FAIL ') + f'/{name}' + ('' if not errs else ': ' + '; '.join(errs)))
    bad += bool(errs)
sys.exit(1 if bad else 0)
