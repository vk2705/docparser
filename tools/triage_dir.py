"""Triage every PDF in a directory: pages, scan vs born-digital, formula storage (inline images vs text)."""
import sys, os, fitz
D = sys.argv[1]
tot = 0
print(f"{'file':14s} {'pages':>5s} {'scan_pages':>10s} {'no_text':>7s} {'inline_imgs':>11s} {'img_pages':>9s} {'landscape':>9s}  producer")
for f in sorted(x for x in os.listdir(D) if x.lower().endswith('.pdf')):
    d = fitz.open(os.path.join(D, f)); n = d.page_count; tot += n
    scan = notext = small = land = 0; small_pages = set()
    for i, p in enumerate(d):
        area = p.rect.width * p.rect.height
        if len(p.get_text()) < 50: notext += 1
        if p.rect.width > p.rect.height or p.rotation: land += 1
        for im in p.get_image_info():
            b = fitz.Rect(im['bbox'])
            if b.width * b.height > 0.7 * area: scan += 1; break
        for im in p.get_image_info():
            b = fitz.Rect(im['bbox'])
            if b.height < 60 and b.width < 450: small += 1; small_pages.add(i)
    print(f"{f:14s} {n:5d} {scan:10d} {notext:7d} {small:11d} {len(small_pages):9d} {land:9d}  {str(d.metadata.get('producer'))[:28]}")
print('TOTAL pages', tot)
