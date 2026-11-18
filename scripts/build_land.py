import os, re, sys, shutil, base64, mimetypes

src, out = sys.argv[1], sys.argv[2]
sub = [d for d in os.listdir(src) if os.path.isdir(os.path.join(src, d)) and d != '__MACOSX']
assert len(sub) == 1, sub
srcdir = os.path.join(src, sub[0])
html = [f for f in os.listdir(srcdir) if f.lower().endswith('.html')]
assert len(html) == 1, html
htmlpath = os.path.join(srcdir, html[0])

shutil.rmtree(out, ignore_errors=True)
os.makedirs(os.path.join(out, 'assets'))
for f in os.listdir(srcdir):
    p = os.path.join(srcdir, f)
    if os.path.isfile(p) and not f.lower().endswith('.html'):
        shutil.copy2(p, os.path.join(out, 'assets', f))

ASSET_REF = re.compile(r'(?:\./)?[^"\'()<>]*_files/')

doc = open(htmlpath, encoding='utf-8', errors='replace').read()
doc = ASSET_REF.sub('assets/', doc)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(doc)

cssp = os.path.join(out, 'assets', 'style.css')
if os.path.exists(cssp):
    css = open(cssp, encoding='utf-8', errors='replace').read()
    open(cssp, 'w', encoding='utf-8').write(ASSET_REF.sub('', css))

print('страница:', html[0])
print('ассетов скопировано:', len(os.listdir(os.path.join(out, 'assets'))))
ext = sorted({os.path.splitext(f)[1] for f in os.listdir(os.path.join(out, 'assets'))})
print('типы:', ' '.join(ext))
print('внешние ссылки в HTML:')
for u in sorted(set(re.findall(r'(?:src|href)="(https?://[^"]+)"', doc))):
    print('  ', u[:110])
print('осталось ссылок вида *_files/:', len(re.findall(r'_files/', doc)))
