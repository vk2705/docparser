"""Score pages for test-worthy content: vector drawings (graphs), images, tables, math glyphs."""
import sys, fitz, re
d = fitz.open(sys.argv[1])
rows = []
for i, p in enumerate(d):
    t = p.get_text()
    draw = len(p.get_drawings())
    imgs = len(p.get_images())
    try: tabs = len(p.find_tables().tables)
    except Exception: tabs = 0
    math = len(re.findall(r'[𝐀-𝟿∑√∆Δλζ=]', t))
    tag = ('рис' in t.lower() or 'график' in t.lower())
    rows.append((i+1, draw, imgs, tabs, math, tag))
print('page drawings imgs tables mathglyphs fig-word')
for r in rows:
    if r[1] > 40 or r[2] or r[3] or r[4] > 25:
        print(*r)
