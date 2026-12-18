"""Shared helpers for the Beyond Familiar tools: paths, ffmpeg discovery, subprocess."""
import glob, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECTS = os.path.join(ROOT, 'projects')
ENGINE = os.path.join(ROOT, 'engine', 'beyond-engine.html')


def project_dir(slug):
    d = os.path.join(PROJECTS, slug)
    if not os.path.isdir(d):
        sys.exit(f'No project folder projects/{slug}. Create it with: python tools/project.py new "<subject>"')
    return d


def out_dir(slug):
    d = os.path.join(project_dir(slug), 'out')
    os.makedirs(d, exist_ok=True)
    return d


def _find(name):
    env = os.environ.get(name.upper())
    if env and os.path.exists(env):
        return env
    p = shutil.which(name)
    if p:
        return p
    # winget installs Gyan.FFmpeg without touching the PATH of already-running shells
    la = os.environ.get('LOCALAPPDATA', '')
    for pat in [os.path.join(la, 'Microsoft', 'WinGet', 'Packages', 'Gyan.FFmpeg*', '*', 'bin', name + '.exe'),
                os.path.join(la, 'Microsoft', 'WinGet', 'Links', name + '.exe'),
                os.path.join('C:\\ffmpeg', 'bin', name + '.exe')]:
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[-1]
    sys.exit(f'{name} not found. Install it (Windows: winget install Gyan.FFmpeg) or set {name.upper()}=<path>.')


def ffmpeg():
    return _find('ffmpeg')


def ffprobe():
    return _find('ffprobe')


def run(cmd, check=True, quiet=False):
    if not quiet:
        print('>', os.path.basename(cmd[0]), ' '.join(cmd[1:8]), '...' if len(cmd) > 8 else '', flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if check and r.returncode:
        print(r.stderr[-4000:], file=sys.stderr)
        sys.exit(r.returncode)
    return r


def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def media_duration(path):
    r = run([ffprobe(), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], quiet=True)
    return float(r.stdout.strip())
