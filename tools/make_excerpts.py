"""Cut test excerpts from downloaded PDFs into samples/ (page numbers are 1-based, inclusive)."""
import fitz
RAW = '/home/ec2-user/docparser/samples/raw/'
OUT = '/home/ec2-user/docparser/samples/'

EXCERPTS = {
    # scan + poor OCR text layer; formulas p8, rotated landscape table p9 (merged cells)
    'sp31_scan_ocrlayer':  ('sp31_13330_2012', [(1, 20)]),
    # born-digital (Word 2010): vector drawings, merged-cell table p9, Word math as Unicode
    'kubsau_word_math':    ('kubsau_gidravlika', [(8, 14), (39, 39), (47, 48)]),
    # Ghostscript PDF: formulas as positioned text fragments, many figures
    'nngasu_gs_formulas':  ('nngasu_hydraulics', [(22, 28), (38, 40)]),
    # Word 2016: formulas from old Equation Editor (Symbol-font glyphs, extract as scattered junk), table with figures in cells
    'zabgu_eqeditor_formulas':  ('zabgu_praktikum', [(15, 17), (27, 27), (74, 74), (101, 101)]),
    # Word 2010: formulas, small graph (p64)
    'kfu_formulas_graph':  ('kfu_posobie2', [(49, 52), (61, 67)]),
}

for name, (src, ranges) in EXCERPTS.items():
    s = fitz.open(RAW + src + '.pdf'); o = fitz.open()
    for a, b in ranges:
        o.insert_pdf(s, from_page=a - 1, to_page=b - 1)
    o.save(OUT + name + '.pdf', garbage=3, deflate=True)
    print(name, o.page_count)

# Image-only copy of the scan (no text layer at all) — simulates a raw scan.
s = fitz.open(RAW + 'sp31_13330_2012.pdf'); o = fitz.open()
for i in range(7, 12):
    p = s[i]; pix = p.get_pixmap(dpi=300, colorspace=fitz.csGRAY)
    np_ = o.new_page(width=p.rect.width, height=p.rect.height)
    np_.insert_image(np_.rect, pixmap=pix)
o.save(OUT + 'sp31_scan_imageonly.pdf', deflate=True)
print('sp31_scan_imageonly', o.page_count, 'chars on p1:', len(o[0].get_text()))
