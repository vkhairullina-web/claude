import re, json, sys

SKIP = ('script', 'style')

def split(doc):
    """[(kind, text)] kind in 'tag'|'text'"""
    out, pos = [], 0
    for m in re.finditer(r'<[^>]+>', doc):
        if m.start() > pos:
            out.append(('text', doc[pos:m.start()]))
        out.append(('tag', m.group(0)))
        pos = m.end()
    if pos < len(doc):
        out.append(('text', doc[pos:]))
    return out

def segments(doc):
    """-> parts, segs  (segs: list of (part_index, kind, value); kind 'text' or attr name)"""
    parts = split(doc)
    segs, skip = [], 0
    for i, (kind, val) in enumerate(parts):
        if kind == 'tag':
            name = re.match(r'</?\s*([a-zA-Z0-9]+)', val)
            name = name.group(1).lower() if name else ''
            if name in SKIP:
                skip += 0 if val.startswith('</') else 1
                skip -= 1 if val.startswith('</') else 0
                skip = max(skip, 0)
            for attr in ('alt', 'placeholder'):
                m = re.search(r'\b%s="([^"]*)"' % attr, val)
                if m and m.group(1).strip():
                    segs.append((i, attr, m.group(1)))
        else:
            if not skip and val.strip() and not re.fullmatch(r'[\s ]*', val):
                segs.append((i, 'text', val))
    return parts, segs

def apply(parts, segs, tr):
    for n, (i, kind, val) in enumerate(segs):
        new = tr.get(str(n))
        if new is None:
            continue
        if kind == 'text':
            lead = re.match(r'\s*', val).group(0)
            tail = re.search(r'\s*$', val).group(0)
            parts[i] = ('text', lead + new + tail)
        else:
            tag = parts[i][1]
            parts[i] = ('tag', re.sub(r'\b%s="[^"]*"' % kind,
                                      lambda m: '%s="%s"' % (kind, new.replace('"', '&quot;')), tag, count=1))
    return ''.join(v for _, v in parts)

if __name__ == '__main__':
    doc = open(sys.argv[2], encoding='utf-8-sig').read()
    parts, segs = segments(doc)
    if sys.argv[1] == 'dump':
        data = [{'n': n, 'k': k, 't': ' '.join(v.split())} for n, (_, k, v) in enumerate(segs)]
        json.dump(data, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print('сегментов:', len(data), '| символов:', sum(len(d['t']) for d in data))
    else:  # apply <src> <translations.json> <out>
        tr = json.load(open(sys.argv[3], encoding='utf-8'))
        open(sys.argv[4], 'w', encoding='utf-8').write(apply(parts, segs, tr))
        print('переведено сегментов:', len(tr), 'из', len(segs))
