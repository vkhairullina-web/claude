import json, re, sys, os, shutil
sys.path.insert(0, 'scripts')
import segs as S
PROF = {
 'al': dict(lang='sq', country='AL', src='nauto/src/index.html', dir='nauto-al', video='vsl487_al.mp4'),
 'at': dict(lang='de', country='AT', src='nauto/src/index.html', dir='nauto-at', video='vsl487_at.mp4'),
 'bg-par': dict(lang='bg', country='BG', src='paraz/src/index.html', dir='paraz-bg', video='vsl487.mp4'),
}
def build(geo):
    p = PROF[geo]
    tr = json.load(open('nauto/tr-%s.json' % geo, encoding='utf-8'))
    doc = open(p['src'], encoding='utf-8-sig').read()
    parts, sgs = S.segments(doc)
    out = S.apply(parts, sgs, tr)
    out = out.replace('<html lang="bg">', '<html lang="%s">' % p['lang'], 1)
    out = out.replace('name="country" value="BG"', 'name="country" value="%s"' % p['country'], 1)
    if p['video'] != 'vsl487.mp4':
        out = out.replace('./vsl487.mp4', './' + p['video'], 1)
    d = p['dir']
    if not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    src_dir = os.path.dirname(p['src'])
    for sub in ('css', 'js', 'images'):
        if os.path.isdir(src_dir + '/' + sub):
            shutil.copytree(src_dir + '/' + sub, d + '/' + sub, dirs_exist_ok=True)
    open(d + '/index.html', 'w', encoding='utf-8').write(out)
    a = re.findall(r'<[^>]+>', doc); b = re.findall(r'<[^>]+>', out)
    ca = ''.join(re.findall(r'<(?:script|style)\b[^>]*>(.*?)</(?:script|style)>', doc, re.S))
    cb = ''.join(re.findall(r'<(?:script|style)\b[^>]*>(.*?)</(?:script|style)>', out, re.S))
    left = [n for n in range(len(sgs)) if str(n) not in tr]
    print('%s: %d/%d | теги %d=%d %s | код %s | не переведено: %s'
          % (geo, len(tr), len(sgs), len(a), len(b), len(a) == len(b), ca == cb, left))
if __name__ == '__main__':
    for g in sys.argv[1:]: build(g)
