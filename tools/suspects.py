"""Flag suspicious spots in a converted Markdown file for human/Claude review.
Usage: suspects.py file.md  -> prints counts and up to 5 examples per check (line numbers)."""
import re, sys, collections
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
checks = {
  # several numbers fused in one table cell: 1,41,31,21,0 or 0,550,700,85
  'glued_numbers': re.compile(r'<td[^>]*>\s*(?:\d+,\d{1,2}){3,}\s*</td>|<td[^>]*>[+\-–]{3,}</td>'),
  # words fused across cell line breaks: lowercase immediately followed by uppercase Cyrillic
  'glued_words': re.compile(r'[а-яё][А-ЯЁ][а-яё]'),
  # chart-to-table text invented by the model
  'details_block': re.compile(r'^<details>'),
  # running header / page code leaking into text
  'header_leak': re.compile(r'^(#+\s*)?(СП|CII|CП|СII)\s*\d+\.\d{5}\.\d{4}\s*$'),
  # page numbers / database banners
  'db_banner': re.compile(r'(Техэксперт|КонсультантПлюс|Страница \d+|Документ предоставлен|Внимание! Документ включен)', re.I),
  # sentence with an empty slot where an inline formula should be
  'empty_slot': re.compile(r'[а-я] , [а-я]|\( \)|значение ,'),
  # Latin look-alikes in math subscripts that should be Cyrillic
  'latin_lookalike': re.compile(r'\\mathrm\s*\{\s*(np|HOM|aHK|Bet|ch|KU|ku|cp)\b'),
  # inline formulas displaced to the end of a sentence
  'clustered_inline': re.compile(r'\$[^$]{1,40}\$\s+\$[^$]{1,40}\$\s+[а-я]'),
}
for name, rx in checks.items():
    hits = [i + 1 for i, l in enumerate(L) if rx.search(l)]
    print(f'{name:17s} {len(hits):4d}  lines {hits[:8]}')
