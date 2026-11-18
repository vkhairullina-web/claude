import re, sys, html
def blocks(path):
    s = open(path, encoding='utf-8-sig', errors='replace').read()
    s = re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>', ' ', s)
    s = re.sub(r'(?is)<!--.*?-->', ' ', s)
    s = re.sub(r'(?i)<img[^>]*alt="([^"]*)"[^>]*>', r'\n[IMG: \1]\n', s)
    s = re.sub(r'(?i)<img[^>]*>', '\n[IMG]\n', s)
    s = re.sub(r'(?i)<(br|/p|/div|/h[1-6]|/li|/td|/tr|/section|/blockquote|/button|/a)[^>]*>', '\n', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    out = []
    for line in s.split('\n'):
        t = ' '.join(line.split())
        if t:
            out.append(t)
    return out
a = blocks(sys.argv[1])
print('ВСЕГО БЛОКОВ:', len(a))
for i, t in enumerate(a):
    print('%3d| %s' % (i, t[:160]))
