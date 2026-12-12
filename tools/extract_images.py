"""MinerU 4 embeds images in the .md as base64 data URIs. Write them out as files under images/
and link them, so the Markdown stays readable and images can be opened separately.
Usage: extract_images.py in.md out_dir   (writes out_dir/<name>.md and out_dir/images/)"""
import base64, os, re, sys
src, out = sys.argv[1], sys.argv[2]
name = os.path.splitext(os.path.basename(src))[0]
os.makedirs(os.path.join(out, 'images'), exist_ok=True)
n = 0
def repl(m):
    global n
    n += 1
    ext = {'jpeg': 'jpg'}.get(m.group(1), m.group(1))
    fn = f'images/{name}_{n:04d}.{ext}'
    with open(os.path.join(out, fn), 'wb') as f:
        f.write(base64.b64decode(m.group(2)))
    return fn
text = open(src, encoding='utf-8').read()
text = re.sub(r'data:image/(\w+);base64,([A-Za-z0-9+/=]+)', repl, text)
open(os.path.join(out, name + '.md'), 'w', encoding='utf-8').write(text)
print(name, 'images:', n)
