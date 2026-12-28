"""Older pages: swap the Tailwind browser script for a ready-made stylesheet.

Run from the repo root, with tailwindcss 3 and its forms plugin installed in the folder given:
    python3 tools/site/older.py /path/to/node/project
"""
import glob, re, subprocess, sys, os
TW = sys.argv[1]
CFG = re.compile(r'[ \t]*<script>\s*tailwind\.config = (\{.*?\n\s*\});?\s*</script>\n?', re.S)
groups = {}
for f in sorted(glob.glob('*.html')):
    s = open(f).read()
    if 'cdn.tailwindcss' not in s or 'q-head' not in s: continue
    name = 'older-projects' if f in ('habitat.html', 'habitat-standard.html', 'north-cyprus.html') else 'older'
    groups.setdefault(name, (CFG.search(s).group(1), []))[1].append(f)
for name, (cfg, files) in groups.items():
    root = os.getcwd()
    conf = f'{TW}/{name}.config.js'
    src = [f'{root}/{f}' for f in files] + [f'{root}/js/*.js', f'{root}/*.js']
    open(conf, 'w').write(f'const c={cfg};\nc.content={src!r};\nmodule.exports=c;\n')
    open(f'{TW}/in.css', 'w').write('@tailwind base;@tailwind components;@tailwind utilities;')
    subprocess.run(['npx', 'tailwindcss', '-c', conf, '-i', f'{TW}/in.css', '-o', f'{root}/css/{name}.css', '--minify'], cwd=TW, check=True)
    for f in files:
        s = CFG.sub('', open(f).read())
        s = re.sub(r'[ \t]*<script src="https://cdn\.tailwindcss\.com[^"]*"></script>\n?', '', s)
        shell = re.search(r'[ \t]*<link[^>]*css/shell\.css[^>]*>\n?', s).group(0)
        s = s.replace(shell, '', 1).replace('</head>', f'<link rel="stylesheet" href="/css/{name}.css">\n{shell.strip()}\n</head>', 1)
        open(f, 'w').write(s)
    print(name, len(files))
