"""Make an open preview copy: hidden from Google, no CRM, no API, and forms that send nothing.

    python3 tools/site/preview_copy.py OUT
"""
import glob, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote

OUT = sys.argv[1]
if os.path.exists(OUT) and os.listdir(OUT):
    sys.exit(OUT + ' is not empty')
os.makedirs(OUT, exist_ok=True)

NOTE = '''document.addEventListener("submit", function (e) {
  e.preventDefault(); e.stopImmediatePropagation();
  var f = e.target, p = f.querySelector(".preview-note") || f.appendChild(document.createElement("p"));
  p.className = "preview-note"; p.setAttribute("role", "status"); p.style.cssText = "margin:16px 0 0;font-size:17px";
  p.textContent = "This is a preview, so nothing was sent. The form works once the site is live.";
}, true);
'''
pages = [f for f in glob.glob('*.html') if not re.match(r'(lp-|preview|trip)', f)]
text = {f: open(f, encoding='utf-8').read() for f in pages}
for f in glob.glob('js/*.js') + glob.glob('css/*.css') + ['data.js']:
    text[f] = open(f, encoding='utf-8').read()
both = '\n'.join(text.values()).replace('video/hero.mp4', 'video/hero-small.mp4')
for f, s in text.items():
    if f.endswith('.html'):
        s = re.sub(r'\s*<script[^>]*src="[^"]*(?:consent-pixel|_vercel/insights)[^"]*"[^>]*></script>', '', s)
        s = re.sub(r'<meta name="robots"[^>]*>', '', s)
        s = s.replace('video/hero.mp4', 'video/hero-small.mp4')
        s = s.replace('href="/crm"', 'href="https://www.nqlgroup.com/crm"')
        s = s.replace('<head>', '<head>\n<meta name="robots" content="noindex, nofollow">\n<script src="/js/preview-note.js"></script>', 1)
    os.makedirs(os.path.dirname(os.path.join(OUT, f)) or OUT, exist_ok=True)
    open(os.path.join(OUT, f), 'w', encoding='utf-8').write(s)
open(os.path.join(OUT, 'js/preview-note.js'), 'w').write(NOTE)
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')

for d in ('fonts', 'media'):
    shutil.copytree(d, os.path.join(OUT, d))
for f in ('icon.svg', 'touch.png'):
    shutil.copy(f, OUT)
for u in set(re.findall(r'(?:images|gallery|video)/[^"\'`?#)<>]+?\.(?:jpe?g|png|webp|avif|svg|mp4|webm|gif)', both)):
    u = unquote(u)
    if os.path.isfile(u):
        os.makedirs(os.path.dirname(os.path.join(OUT, u)), exist_ok=True)
        shutil.copy(u, os.path.join(OUT, u))


def shrink(f):
    # Lighter pictures for the preview only. sips comes with macOS, convert with ImageMagick.
    if shutil.which('sips'):
        cmd = ['sips', '-Z', '1080', '-s', 'format', 'jpeg', '-s', 'formatOptions', '55', f]
    else:
        cmd = ['convert', f, '-resize', '1080x1080>', '-quality', '62', f]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


big = [f for f in glob.glob(OUT + '/images/**/*.jp*g', recursive=True) if os.path.getsize(f) > 90000]
with ThreadPoolExecutor(4) as pool:
    list(pool.map(shrink, big))

cfg = json.load(open('vercel.json'))
keep = [r for r in cfg['redirects'] if not any(h.get('type') == 'host' for h in r.get('has', []))]
json.dump({'cleanUrls': True, 'trailingSlash': False, 'redirects': keep,
           'headers': [{'source': '/(.*)', 'headers': [{'key': 'X-Robots-Tag', 'value': 'noindex, nofollow'}]}]},
          open(os.path.join(OUT, 'vercel.json'), 'w'), indent=1)
size = sum(os.path.getsize(os.path.join(r, x)) for r, _, fs in os.walk(OUT) for x in fs)
print(len(pages), 'pages', round(size / 1e6), 'MB')
