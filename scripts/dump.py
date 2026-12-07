"""Дамп видимого текста с нумерацией ПО ИСХОДНИКУ (не по собранному файлу).
Пустые сегменты при повторном разборе исчезают и сдвигают нумерацию — отсюда
берём индексы из исходной сегментации и значения из словаря перевода."""
import json, sys, os, glob
sys.path.insert(0, 'scripts')
from segs import segments

def dump(src_path, dicts, out_path):
    _, sgs = segments(open(src_path, encoding='utf-8-sig').read())
    tr = {}
    for d in dicts:
        if os.path.exists(d):
            tr.update(json.load(open(d, encoding='utf-8')))
    with open(out_path, 'w', encoding='utf-8') as f:
        for n, (_, k, v) in enumerate(sgs):
            t = tr.get(str(n), ' '.join(v.split()))
            t = ' '.join(t.split())
            if t:
                f.write('[%d]%s %s\n' % (n, '(' + k + ')' if k != 'text' else '', t))
    print('дамп', out_path, '— нумерация по исходнику')

if __name__ == '__main__':
    dump(sys.argv[1], sys.argv[3:], sys.argv[2])
