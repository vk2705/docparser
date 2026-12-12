"""Count what survived into a DOCX: native equations, raw-TeX leftovers, tables, merged cells, images."""
import sys, zipfile, re
for p in sys.argv[1:]:
    z = zipfile.ZipFile(p); x = z.read('word/document.xml').decode('utf-8')
    omml = len(re.findall(r'<m:oMath>', x))
    raw = len(re.findall(r'\\(?:frac|sum|mathrm|text|left|right|begin|alpha|beta|sqrt)\b', re.sub(r'<m:oMath>.*?</m:oMath>', '', x, flags=re.S)))
    tbl = x.count('<w:tbl>'); merges = x.count('<w:gridSpan') + x.count('<w:vMerge')
    imgs = sum(1 for n in z.namelist() if n.startswith('word/media/'))
    print(f"{p.split('/')[-1]:45s} omml={omml:4d} rawTeX={raw:3d} tables={tbl:3d} merges={merges:4d} images={imgs:3d}")
