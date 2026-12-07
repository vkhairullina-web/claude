import json, re, subprocess, sys, os
sys.path.insert(0, 'scripts')
from segs import segments, apply

SRC = 'sed-src/index.html'
PROF = {
 'be': dict(lang='fr', country='BE', video='fr_123.mp4', dic='sed/be.json'),
 'pl': dict(lang='pl', country='PL', video='pl_123.mp4', dic='sed/pl.json'),
 'pt': dict(lang='pt', country='PT', video='pt_123.mp4', dic='sed/pt.json'),
 'bd': dict(lang='bn', country='BD', video='bn_123.mp4', dic='sed/bd.json'),
 'cz': dict(lang='cs', country='CZ', video='cz_123.mp4', dic='sed/cz.json'),
 'gr': dict(lang='el', country='GR', video='gr_123.mp4', dic='sed/gr.json'),
 'mne': dict(lang='sr', country='ME', video='me_123.mp4', dic='sed/mne.json'),
 'es': dict(lang='es', country='ES', video='es_123.mp4', dic='sed/es.json'),
 'tr': dict(lang='tr', country='TR', video='tr_123.mp4', dic='sed/tr.json'),
 'latam': dict(lang='es', country='{country}', video='latam_123.mp4', dic='sed/latam.json'),
 'py': dict(lang='es', country='PY', video='py_123.mp4', dic='sed/py.json'),
 'pa': dict(lang='es', country='PA', video='pa_123.mp4', dic='sed/pa.json'),
}
SRCDOC = open(SRC, encoding='utf-8-sig').read()
FR = re.compile(r'\b(?:Nom|Numéro|boîtes?|Cliquez|Commandez|Répondre|Commentaires|minutes|Se termine|REMÈDE|RÉDUCTION|MÉDIAS|DÉPÊCHEZ|Mise à jour|ENVOYER|J’aime|il y a)\b')

for geo, p in PROF.items():
    parts, segs = segments(SRCDOC)
    tr = json.load(open(p['dic'], encoding='utf-8'))
    fx = 'sed/fix-%s.json' % geo
    nfix = 0
    if os.path.exists(fx):
        f2 = json.load(open(fx, encoding='utf-8')); nfix = len(f2); tr.update(f2)
    out = apply(parts, segs, tr)
    out = re.sub(r'<html lang="[^"]*"', '<html lang="%s"' % p['lang'], out, count=1)
    out = re.sub(r'(name="country" value=")[^"]*"', r'\g<1>%s"' % p['country'], out, count=1)
    out = out.replace('./fr_123.mp4', './' + p['video'])
    d = 'sed-' + geo
    os.makedirs(d, exist_ok=True)
    open(d + '/index.html', 'w', encoding='utf-8').write(out)
    # verification
    tags_a = len(re.findall(r'<[^>]+>', SRCDOC)); tags_b = len(re.findall(r'<[^>]+>', out))
    code_a = re.findall(r'<script\b[^>]*>(.*?)</script>|<style\b[^>]*>(.*?)</style>', SRCDOC, re.S)
    code_b = re.findall(r'<script\b[^>]*>(.*?)</script>|<style\b[^>]*>(.*?)</style>', out, re.S)
    na = re.findall(r'\d+', re.sub(r'<(script|style)\b.*?</\1>', '', SRCDOC, flags=re.S))
    nb = re.findall(r'\d+', re.sub(r'<(script|style)\b.*?</\1>', '', out, flags=re.S))
    left = 0 if geo == 'be' else len(FR.findall(re.sub(r'<(script|style)\b.*?</\1>', '', out, flags=re.S)))
    from collections import Counter
    ca, cb = Counter(na), Counter(nb)
    print('%s: %d/%d (+%d правок) | теги %s | код %s | фр.остатки %d | числа -%s +%s' % (
        geo, len(tr), len(segs), nfix, tags_a == tags_b, code_a == code_b, left,
        sorted((ca-cb).elements()), sorted((cb-ca).elements())))
