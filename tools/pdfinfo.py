"""Quick PDF triage: pages, and per-page text length / image count (scan detection)."""
import sys, fitz
d = fitz.open(sys.argv[1])
step = int(sys.argv[2]) if len(sys.argv) > 2 else 10
print('pages', d.page_count, '| producer:', d.metadata.get('producer'))
for i in range(0, d.page_count, step):
    p = d[i]; t = p.get_text()
    print(i + 1, 'chars', len(t), 'imgs', len(p.get_images()), repr(t[:70]))
