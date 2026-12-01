import json, re, sys, os, shutil, glob
sys.path.insert(0, 'scripts')
import segs as S
SRC = 'off52-src/52567_offer_archive'
PROF = {
 'ba': dict(lang='bs', country='BA'), 'cz': dict(lang='cs', country='CZ'),
 'mk': dict(lang='mk', country='MK'), 'pl': dict(lang='pl', country='PL'),
 'de': dict(lang='de', country='DE'), 'sk': dict(lang='sk', country='SK'),
 'hr': dict(lang='hr', country='HR'), 'si': dict(lang='sl', country='SI'),
 'me': dict(lang='sr', country='ME'), 'rs': dict(lang='sr', country='RS'),
}
def build(geo):
    p = PROF[geo]
    tr = {}
    for f in sorted(glob.glob('off52/%s-[0-9].json' % geo)):
        tr.update(json.load(open(f, encoding='utf-8')))
    fx = 'off52/fix-%s.json' % geo
    nfix = 0
    if os.path.exists(fx):
        f2 = json.load(open(fx, encoding='utf-8'))
        nfix = len(f2)
        tr.update(f2)
    doc = open(SRC + '/index.html', encoding='utf-8-sig').read()
    parts, sgs = S.segments(doc)
    out = S.apply(parts, sgs, tr)
    out = out.replace('<html lang="hu"', '<html lang="%s"' % p['lang'], 1)
    out = out.replace('name="country" value="HU"', 'name="country" value="%s"' % p['country'], 1)
    if geo == 'mk':
        for a, b in (('белите дробови', 'плуќата'), ('бели дробови', 'плуќа'),
                     ('белиот дроб', 'плуќата'), ('БЕЛИТЕ ДРОБОВИ', 'ПЛУЌАТА'),
                     ('дворник', 'троскот'), ('Дворник', 'Троскот'),
                     ('ДВОРНИК', 'ТРОСКОТ'), ('саѓата', 'саѓите'),
                     ('САЃАТА', 'САЃИТЕ'), ('попрлав', 'порапав')):
            out = out.replace(a, b)
    d = 'omni-' + geo
    if not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
        for sub in ('css', 'js', 'images'):
            if os.path.isdir(SRC + '/' + sub):
                shutil.copytree(SRC + '/' + sub, d + '/' + sub, dirs_exist_ok=True)
    open(d + '/index.html', 'w', encoding='utf-8').write(out)
    a = re.findall(r'<[^>]+>', doc); b = re.findall(r'<[^>]+>', out)
    ca = ''.join(re.findall(r'<(?:script|style)\b[^>]*>(.*?)</(?:script|style)>', doc, re.S))
    cb = ''.join(re.findall(r'<(?:script|style)\b[^>]*>(.*?)</(?:script|style)>', out, re.S))
    hu = re.compile(r'[\u0151\u0171\u0150\u0170]|Magyar|k\u00f6h\u00f6g|t\u00fcd\u0151|\u00e9ves')
    left_hu = [n for n, (i, k, v) in enumerate(S.segments(out)[1]) if hu.search(v)]
    def nums(d2):
        pp, ss = S.segments(d2)
        return {(n, re.sub(r'[\s.,]', '', m)) for n, (i, k, v) in enumerate(ss)
                for m in re.findall(r'\d[\d\s.]*\d|\d', v)}
    lost = sorted(nums(doc) - nums(out)); got = sorted(nums(out) - nums(doc))
    print('%s: %d/%d (+%d правок) | теги %s | код %s | венг.остатки %d | числа -%s +%s'
          % (geo, len(tr), len(sgs), nfix, len(a) == len(b), ca == cb, len(left_hu), lost, got))
if __name__ == '__main__':
    for g in sys.argv[1:]: build(g)
