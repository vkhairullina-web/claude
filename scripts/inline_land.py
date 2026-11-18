import os, re, sys, base64, mimetypes

src_dir, out_file = sys.argv[1], sys.argv[2]
A = os.path.join(src_dir, 'assets')

def data_uri(name):
    p = os.path.join(A, os.path.basename(name))
    if not os.path.exists(p):
        return None
    mime = mimetypes.guess_type(p)[0] or 'application/octet-stream'
    return 'data:%s;base64,%s' % (mime, base64.b64encode(open(p, 'rb').read()).decode())

doc = open(os.path.join(src_dir, 'index.html'), encoding='utf-8').read()

# 1) CSS -> <style>, with url() inlined
def css_text(name):
    css = open(os.path.join(A, name), encoding='utf-8', errors='replace').read()
    def u(m):
        ref = m.group(1).strip('\'"')
        if ref.startswith(('data:', 'http')):
            return m.group(0)
        d = data_uri(ref)
        return 'url(%s)' % d if d else m.group(0)
    return re.sub(r'url\(([^)]+)\)', u, css)

doc = re.sub(r'<link[^>]+rel="stylesheet"[^>]*href="assets/([^"]+)"[^>]*>',
             lambda m: '<style>\n' + css_text(m.group(1)) + '\n</style>', doc)

# 2) <script src="assets/x.js"> -> inline
def js(m):
    name = os.path.basename(m.group(1))
    p = os.path.join(A, name)
    if not os.path.exists(p):
        return m.group(0)
    code = open(p, encoding='utf-8', errors='replace').read()
    return '<script>\n' + code + '\n</script>'
doc = re.sub(r'<script[^>]*src="assets/([^"]+)"[^>]*>\s*</script>', js, doc)

# 3) images / favicon -> data URI
def ref(m):
    d = data_uri(m.group(2))
    return '%s="%s"' % (m.group(1), d) if d else m.group(0)
doc = re.sub(r'(src|href)="assets/([^"]+)"', ref, doc)

open(out_file, 'w', encoding='utf-8').write(doc)
print('единый файл:', out_file, '%.1f MB' % (os.path.getsize(out_file) / 1e6))
print('осталось ссылок на assets/:', len(re.findall(r'assets/', doc)))
