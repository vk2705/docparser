"""Post-clean MinerU Markdown before DOCX.
1) Drop <details>…</details> blocks: MinerU adds its own description of each picture there, and for charts it
   invents approximate number tables ("~45") that are not in the document.
2) Drop running headers: a standalone line with the document code (e.g. "## СП 33.13330.2012", OCR'd as
   "CII 33.13330.2012") after the title page.
Usage: cleanup_md.py in.md out.md"""
import re, sys
text = open(sys.argv[1], encoding='utf-8').read()
text, n_details = re.subn(r'\n?<details>.*?</details>\n?', '\n', text, flags=re.S)
code = re.compile(r'^(#+\s*)?(СП|CII|CП|СII|C\s?П)\s*\d+\.\d{5}\.\d{4}\s*$')
lines = text.split('\n'); out = []; n_hdr = 0
for i, l in enumerate(lines):
    if i > 10 and code.match(l.strip()):
        n_hdr += 1; continue
    out.append(l)
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out))
print(f'details removed: {n_details}, running headers removed: {n_hdr}')
