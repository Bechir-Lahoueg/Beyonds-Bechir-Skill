"""Render every shot of a project on the GPU, each to its own MP4, plus the music/effects bed.

How it works
  1. builds projects/<slug>/short.html (engine + shots.js);
  2. serves the repository on 127.0.0.1 and accepts the page's uploads into projects/<slug>/out/;
  3. starts a separate Chrome (own profile, so it never touches your normal browser) with
     --force_high_performance_gpu, which puts WebGL on the discrete NVIDIA GPU on hybrid laptops;
  4. the page renders every frame at 1080x1920 and encodes it with WebCodecs H.264 (hardware requested),
     uploading shot_XX.mp4 as each shot finishes, then audio_bed.wav, timeline.json and done.json;
  5. checks the GPU the page actually rendered on (WEBGL_debug_renderer_info) and fails if it is not the one required.

Shots are saved one by one, so a failure never loses finished shots: re-run with --only 05,06 or --from 5.

Usage: python tools/render_shots.py <slug> [--only 03,05|audio] [--from N] [--require-gpu NVIDIA] [--allow-any-gpu] [--timeout 1800]
"""
import argparse, glob, http.server, json, os, re, shutil, socketserver, subprocess, sys, threading, time
from common import ROOT, out_dir, save_json
from build_page import build

SAFE = re.compile(r'^[A-Za-z0-9_.-]{1,80}$')


def chrome_path():
    env = os.environ.get('CHROME')
    if env and os.path.exists(env):
        return env
    cands = [r'%ProgramFiles%\Google\Chrome\Application\chrome.exe', r'%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe',
             r'%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe', r'%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe',
             r'%ProgramFiles%\Microsoft\Edge\Application\msedge.exe']
    for c in cands:
        p = os.path.expandvars(c)
        if os.path.exists(p):
            return p
    for n in ['google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge']:
        p = shutil.which(n)
        if p:
            return p
    sys.exit('Chrome or Edge not found. Install Chrome or set CHROME=<path to chrome.exe>.')


def serve(out):
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=ROOT, **k)

        def log_message(self, *a):
            pass

        def end_headers(self):
            self.send_header('Cache-Control', 'no-store')
            super().end_headers()

        def do_POST(self):
            name = self.path[len('/upload/'):] if self.path.startswith('/upload/') else ''
            if not SAFE.match(name):
                self.send_error(400, 'bad name')
                return
            n = int(self.headers.get('Content-Length', '0'))
            data = self.rfile.read(n)
            tmp = os.path.join(out, name + '.part')
            with open(tmp, 'wb') as f:
                f.write(data)
            os.replace(tmp, os.path.join(out, name))
            self.send_response(200)
            self.end_headers()

    class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    srv = S(('127.0.0.1', 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slug')
    ap.add_argument('--only', help='comma-separated shot ids, and/or "audio"')
    ap.add_argument('--from', dest='frm', type=int, help='start at this shot number (1-based)')
    ap.add_argument('--require-gpu', default='NVIDIA', help='substring the WebGL renderer must contain (default NVIDIA)')
    ap.add_argument('--allow-any-gpu', action='store_true', help='accept any GPU (the report still says which one was used)')
    ap.add_argument('--timeout', type=int, default=1800)
    ap.add_argument('--keep-open', action='store_true', help='leave the render browser open afterwards')
    a = ap.parse_args()

    build(a.slug)
    out = out_dir(a.slug)
    for f in ['done.json', 'error.json', 'gpu.json', 'progress.json']:
        p = os.path.join(out, f)
        if os.path.exists(p):
            os.remove(p)
    srv = serve(out)
    port = srv.server_address[1]
    q = 'auto=1' + (f'&only={a.only}' if a.only else '') + (f'&from={a.frm}' if a.frm else '')
    url = f'http://127.0.0.1:{port}/projects/{a.slug}/short.html?{q}'
    prof = os.path.join(ROOT, '.cache', 'chrome-render')
    os.makedirs(prof, exist_ok=True)
    flags = ['--user-data-dir=' + prof, '--force_high_performance_gpu', '--ignore-gpu-blocklist', '--no-first-run', '--no-default-browser-check',
             '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows',
             '--window-size=560,1000', '--new-window', url]
    print('render page:', url)
    t0 = time.time()
    proc = subprocess.Popen([chrome_path()] + flags, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    gpu_checked, last = False, ''
    try:
        while True:
            time.sleep(1)
            if os.path.exists(os.path.join(out, 'error.json')):
                err = json.load(open(os.path.join(out, 'error.json'), encoding='utf-8'))
                sys.exit('Render failed in the page: ' + err.get('message', '?') + '\n' + (err.get('stack') or '')[:1500])
            g = os.path.join(out, 'gpu.json')
            if not gpu_checked and os.path.exists(g):
                gpu = json.load(open(g, encoding='utf-8')).get('gpu', 'unknown')
                print('WebGL renderer:', gpu)
                if not a.allow_any_gpu and a.require_gpu.lower() not in gpu.lower():
                    sys.exit(f'Stopped: the page is rendering on "{gpu}", not on {a.require_gpu}. '
                             'On a hybrid laptop set Chrome to "High performance" in Windows Settings > System > Display > Graphics, '
                             'close every Chrome window and run again, or pass --allow-any-gpu to accept it.')
                gpu_checked = True
            p = os.path.join(out, 'progress.json')
            if os.path.exists(p):
                try:
                    sh = json.load(open(p, encoding='utf-8'))['shots']
                    msg = ', '.join(f"{s['id']} {s['secs']}s" for s in sh)
                    if msg != last:
                        print('rendered:', msg, flush=True)
                        last = msg
                except (ValueError, KeyError):
                    pass
            if os.path.exists(os.path.join(out, 'done.json')):
                break
            if proc.poll() is not None and time.time() - t0 > 15:
                sys.exit('The render browser closed before finishing.')
            if time.time() - t0 > a.timeout:
                sys.exit(f'Timed out after {a.timeout} s. Finished shots are kept in {out}.')
    finally:
        if not a.keep_open and proc.poll() is None:
            proc.terminate()
        srv.shutdown()
    done = json.load(open(os.path.join(out, 'done.json'), encoding='utf-8'))
    done['wallSecs'] = round(time.time() - t0, 1)
    done['gpuVerified'] = a.require_gpu.lower() in done.get('gpu', '').lower()
    save_json(os.path.join(out, 'render_report.json'), done)
    print(f"done: {len(done['shots'])} shot(s) in {done['totalSecs']:.1f} s on {done['gpu']}")
    print(f"encoder: {done.get('codec')} (hardware acceleration {done.get('hw')} requested)")


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
