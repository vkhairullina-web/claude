import json, re, sys, os, shutil
sys.path.insert(0, 'scripts')
import segs as S

SRC = 'geo6/src/index.html'
PROF = {
 'al': dict(lang='sq', country='AL', dir='lander-al'),
 'mk': dict(lang='mk', country='MK', dir='lander-mk6'),
 'rs': dict(lang='sr', country='RS', dir='lander-rs'),
 'bg': dict(lang='bg', country='BG', dir='lander-bg6'),
 'hr': dict(lang='hr', country='HR', dir='lander-hr6'),
 'lv': dict(lang='lv', country='LV', dir='lander-lv'),
}

def build(geo):
    p = PROF[geo]
    tr = {}
    for n in (1, 2, 3):
        f = 'geo6/%s-%d.json' % (geo, n)
        if os.path.exists(f):
            tr.update(json.load(open(f, encoding='utf-8')))
    doc = open(SRC, encoding='utf-8-sig').read()
    parts, sgs = S.segments(doc)
    out = S.apply(parts, sgs, tr)
    # code-level locale: html lang + hidden country field
    out = out.replace('<html lang="tr" ', '<html lang="%s" ' % p['lang'], 1)
    out = out.replace('name="country" value="TR"', 'name="country" value="%s"' % p['country'], 1)
    d = p['dir']
    if not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
        for sub in ('css', 'js', 'images'):
            shutil.copytree('lander-tr/' + sub, d + '/' + sub, dirs_exist_ok=True)
    open(d + '/index.html', 'w', encoding='utf-8').write(out)
    # checks
    src_tags = re.findall(r'<[^>]+>', doc)
    out_tags = re.findall(r'<[^>]+>', out)
    assert len(src_tags) == len(out_tags), 'tag count %d != %d' % (len(src_tags), len(out_tags))
    code_s = ''.join(re.findall(r'<(?:script|style)\b[^>]*>(.*?)</(?:script|style)>', doc, re.S))
    code_o = ''.join(re.findall(r'<(?:script|style)\b[^>]*>(.*?)</(?:script|style)>', out, re.S))
    assert code_s == code_o, 'script/style content changed'
    left = [n for n, (_, k, v) in enumerate(sgs) if str(n) not in tr]
    print('%s: %d/%d сегментов переведено, непереведённых: %s' % (geo, len(tr), len(sgs), left))
    return out

if __name__ == '__main__':
    for g in sys.argv[1:]:
        build(g)
