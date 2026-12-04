import json, re, sys, os
sys.path.insert(0, 'scripts')
from segs import segments, apply
SRC = 'lunge-src/index.html'
PROF = {
 'si': dict(lang='sl', country='SI', video='si838.mp4'),
 'ba': dict(lang='bs', country='BA', video='ba838.mp4'),
 'hu': dict(lang='hu', country='HU', video='hu838.mp4'),
}
DE = re.compile(r'[äöüßÄÖÜ]|\b(?:Packungen|Hier|klicken|Jetzt|bestellen|Antworten|Kommentare|Minuten|RABATT|MEDIEN|BEEILEN|Aktualisierung|Gefällt|Telefonnummer)\b')
strip = lambda t: re.sub(r'<(script|style)\b.*?</\1>', '', t, flags=re.S)

def build(geo):
    p = PROF[geo]
    src = open(SRC, encoding='utf-8-sig').read()
    tr = json.load(open('lunge/%s.json' % geo, encoding='utf-8'))
    nfix = 0
    fx = 'lunge/fix-%s.json' % geo
    if os.path.exists(fx):
        f2 = json.load(open(fx, encoding='utf-8')); nfix = len(f2); tr.update(f2)
    parts, sgs = segments(src)
    out = apply(parts, sgs, tr)
    out = re.sub(r'<html lang="[^"]*"', '<html lang="%s"' % p['lang'], out, count=1)
    out = re.sub(r'(name="country" value=")[^"]*"', r'\g<1>%s"' % p['country'], out, count=1)
    out = out.replace('./vsl838.mp4', './' + p['video'])
    d = 'lunge-' + geo
    os.makedirs(d, exist_ok=True)
    open(d + '/index.html', 'w', encoding='utf-8').write(out)
    with open('lunge/text-%s.txt' % geo, 'w', encoding='utf-8') as f:
        for n, (_, k, v) in enumerate(segments(out)[1]):
            t = ' '.join(v.split())
            if t: f.write('[%d]%s %s\n' % (n, '(' + k + ')' if k != 'text' else '', t))
    from collections import Counter
    ta = len(re.findall(r'<[^>]+>', src)); tb = len(re.findall(r'<[^>]+>', out))
    ca = re.findall(r'<script\b[^>]*>(.*?)</script>|<style\b[^>]*>(.*?)</style>', src, re.S)
    cb = re.findall(r'<script\b[^>]*>(.*?)</script>|<style\b[^>]*>(.*?)</style>', out, re.S)
    na = Counter(re.findall(r'\d+', strip(src))); nb = Counter(re.findall(r'\d+', strip(out)))
    print('%s: %d/%d (+%d правок) | теги %s | код %s | нем.остатки %d | числа -%s +%s' % (
        geo, len(tr), len(sgs), nfix, ta == tb, ca == cb, len(DE.findall(strip(out))),
        sorted((na - nb).elements()), sorted((nb - na).elements())))

if __name__ == '__main__':
    for g in sys.argv[1:]: build(g)
