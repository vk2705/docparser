"""Repair MinerU Markdown of a BORN-DIGITAL PDF using the PDF's own text layer as the dictionary.
Every change must be backed by the text layer, so nothing is guessed:
 1) glued words (line break inside a table cell lost its space): "застроеннаянезастроенная" ->
    "застроенная незастроенная", only if the token is not a PDF word and splits into PDF words in exactly one way;
 2) split words (hyphenation leftover): "попереч ными" -> "поперечными", only if the joined word is a PDF word and
    at least one half is not;
 3) Latin look-alikes in formula subscripts: \\mathrm{cyr.max} -> \\mathrm{сут.max}, only if the Cyrillic reading of
    each part is a PDF word and the Latin one is not;
 4) table notes glued into one cell: "Примечания1 ... зоне.2 ..." -> one row per note.
Usage: fix_by_textlayer.py pdftext.txt in.md out.md [start-marker]  — prints every change to stdout (keep it as a log).
start-marker: fix only after the first line containing it — for PDFs whose first pages are scans with a garbage
text layer (then the dictionary lacks their words)."""
import collections, re, sys

pdf = open(sys.argv[1], encoding='utf-8').read().replace('\r', '')
# pdfium writes U+FFFE for a hyphen: at a line end it is a word break (drop it), inside a line it is a
# compound word's hyphen ("объемно-планировочным", keep it as "-").
pdf = re.sub(r'[\ufffe\u00ad\x02]\n', '', pdf)
pdf = re.sub(r'[\ufffe\x02]', '-', pdf)
# A hyphen at a line end is a compound word's own hyphen ("объемно-\nпланировочным"): keep it. Word marks
# real word breaks with a soft hyphen (pdfium: U+FFFE), removed above.
pdf = re.sub(r'(\w)-\n(\w)', r'\1-\2', pdf)
VOC = collections.Counter(w.lower() for w in re.findall(r'[А-Яа-яЁёA-Za-z]+', pdf))
# Words set letter-spaced in the PDF ("П р и м е ч а н и е") are words too.
for sp in re.findall(r'(?<!\S)(?:[А-ЯЁа-яё] ){3,}[А-ЯЁа-яё](?!\S)', pdf):
    VOC[sp.replace(' ', '').lower()] += 1
md = open(sys.argv[2], encoding='utf-8').read()
log = []

def known(w): return VOC.get(w.lower(), 0) > 0

def splits(tok):
    """All ways to cut tok into 2–4 PDF words (each piece 2+ letters)."""
    res = []
    def rec(rest, parts):
        if not rest:
            if len(parts) > 1: res.append(parts)
            return
        if len(parts) >= 4 or len(res) > 20: return
        # a one-letter preposition/conjunction may lead: "сполыньями" -> "с полыньями"
        if not parts and rest[0] in 'свикоуаСВИКОУА' and known(rest[1:]):
            rec(rest[1:], [rest[0]])
        for i in range(2, len(rest) + 1):
            if known(rest[:i]): rec(rest[i:], parts + [rest[:i]])
    rec(tok, [])
    return res

def fix_text(seg):
    def glue(m):
        tok = m.group(0)
        if known(tok) or len(tok) < 6: return tok
        camel = re.split(r'(?<=[а-яё])(?=[А-ЯЁ])', tok)
        if len(camel) > 1 and all(known(c) for c in camel):
            new = ' '.join(camel); log.append(f'glued: {tok} -> {new}'); return new
        s = splits(tok)
        if not s: return tok
        best = min(len(x) for x in s)
        s = [x for x in s if len(x) == best]
        if len(s) != 1: return tok
        new = ' '.join(s[0]); log.append(f'glued: {tok} -> {new}'); return new
    seg = re.sub(r'[А-Яа-яЁё]+', glue, seg)
    def join(m):
        a, b = m.group(1), m.group(2)
        # join unless both halves are real words used at least as often as the joined one ("не обязательно")
        if known(a + b) and (not (known(a) and known(b)) or VOC[(a + b).lower()] >= min(VOC[a.lower()], VOC[b.lower()])):
            log.append(f'split: {a} {b} -> {a + b}'); return a + b
        return m.group(0)
    seg = re.sub(r'([А-Яа-яЁё]{2,}) ([а-яё]{2,})', join, seg)
    def dejoin(m):   # hyphenation kept by OCR: "водонепро-ницаемости", "попереч- ными"
        a, b = m.group(1), m.group(2)
        if known(a + b) and not (known(a) and known(b)):
            log.append(f'hyphen: {m.group(0)} -> {a + b}'); return a + b
        return m.group(0)
    seg = re.sub(r'([А-Яа-яЁё]{2,})- ?([а-яё]{2,})', dejoin, seg)
    def item(m):     # list items inside a table cell lost their break: "лотковб) прочие" -> "лотков; б) прочие"
        w, it = m.group(1), m.group(2)
        if known(w) and not known(w + it[0]):
            log.append(f'item: {w}{it} -> {w}; {it}'); return f'{w}; {it}'
        return m.group(0)
    seg = re.sub(r'([А-Яа-яЁё]{3,})([а-ж]\) )', item, seg)
    seg = re.sub(r'(?<=[А-Яа-яЁё]):(?=[а-ж]\) )', ': ', seg)
    return re.sub(r'(?<![A-Za-zА-Яа-яЁё\\])(?=[A-Za-zА-Яа-яЁё]*[A-Za-z])[A-Za-zА-Яа-яЁё]{2,}(?![A-Za-zА-Яа-яЁё])', latin_code, seg)

def latin_code(m):
    """A Latin or mixed token that is not in the PDF but whose Cyrillic reading is (exact case): a misread code."""
    tok = m.group(0)
    if VOC_EXACT_ANY.get(tok, 0) > 0 or known(tok): return tok
    c = cyr_reading(tok)
    if c: log.append(f'code: {tok} -> {c}'); return c
    return tok

# Each Latin letter OCR may have produced for a Cyrillic one (italic "т" is read as "m" or "r", "ч" as "q", ...).
LOOK = {'a': 'аА', 'c': 'сС', 'e': 'еЕ', 'o': 'оО', 'p': 'рР', 'x': 'хХ', 'y': 'уУ', 'k': 'кК', 'm': 'мт', 'n': 'пн',
        'r': 'гт', 't': 'т', 'u': 'иц', 'f': 'ф', 'q': 'ч', 'b': 'ь', '6': 'б', '0': 'о',
        'A': 'А', 'B': 'Вв', 'C': 'Сс', 'E': 'Е', 'H': 'Нн', 'K': 'Кк', 'M': 'Мм', 'O': 'Оо', 'P': 'Рр', 'T': 'Тт',
        'X': 'Хх', 'Y': 'У', 'U': 'У', 'F': 'Ф'}
VOC_EXACT = collections.Counter(re.findall(r'[А-Яа-яЁё]+', pdf))
VOC_EXACT_ANY = collections.Counter(re.findall(r'[А-Яа-яЁёA-Za-z]+', pdf))
def cyr_reading(p):
    """The one Cyrillic reading of a Latin token that occurs in the PDF text, else None."""
    opts = [['ч'] if ch == 'q' else list(LOOK.get(ch, ch) + (ch if '\u0400' <= ch <= '\u04ff' else '')) for ch in p]
    opts = [list(dict.fromkeys(o)) for o in opts]
    cands = ['']
    for o in opts:
        cands = [c + x for c in cands for x in o]
        if len(cands) > 256: return None
    hits = {c for c in cands if re.fullmatch(r'[А-Яа-яЁё]+', c) and VOC_EXACT.get(c, 0) > 0}
    return hits.pop() if len(hits) == 1 else None

def fix_math(seg):
    def sub(m):
        body = m.group(2)
        if not re.search(r'[A-Za-z]', body): return m.group(0)
        parts = re.split(r'([.\s,()])', body)
        out = []
        for p in parts:
            c = None
            # 2+ characters only: a lone letter ("x" for "ж") has too many readings to decide from the text layer.
            if len(p) >= 2 and re.fullmatch(r'[A-Za-z0-9]+', p) and re.search(r'[A-Za-z]', p) and not known(p):
                c = cyr_reading(p)
            elif p == 'q' and '.' in body:   # "q.max" is "ч.max"
                c = 'ч'
            out.append(c or p)
        new = ''.join(out)
        if new != body: log.append(f'latin: {body} -> {new}')
        return m.group(1) + new + '}'
    seg = re.sub(r'(\\(?:mathrm|text)\s*\{)([^{}]*)\}', sub, seg)
    # codes written in math outside \mathrm ("OTP \longrightarrow CkFP"); LaTeX command names are skipped
    return re.sub(r'(?<![A-Za-zА-Яа-яЁё\\{])(?=[A-Za-zА-Яа-яЁё]*[A-Za-z])[A-Za-zА-Яа-яЁё]{2,}(?![A-Za-zА-Яа-яЁё])', latin_code, seg)

def fix_notes(seg):
    def cell(m):
        attrs, body = m.group(1), m.group(2)
        if not re.match(r'\s*Примечани', body): return m.group(0)
        items = re.split(r'(?<=[.;:а-яё)])(?=\d{1,2} [А-ЯЁ])', body)
        items = re.split(r'(?<=^Примечания)(?=\d)|(?<=^Примечание)(?=\d)', items[0]) + items[1:]
        if len(items) == 1: return m.group(0)
        log.append(f'notes: split into {len(items)} rows')
        return f'<td{attrs}>' + f'</td></tr><tr><td{attrs}>'.join(i.strip() for i in items) + '</td>'
    return re.sub(r'<td([^>]*)>(.*?)</td>', cell, seg, flags=re.S)

# Walk the document: math ($$…$$, $…$) and tags are kept apart from plain text.
head = ''
if len(sys.argv) > 4:
    k = md.find(sys.argv[4]); head, md = md[:k], md[k:]
pieces = re.split(r'(\$\$.*?\$\$|\$[^$\n]+\$|<[^>]+>)', md, flags=re.S)
out = []
for p in pieces:
    if p.startswith('$'): out.append(fix_math(p))
    elif p.startswith('<'): out.append(p)
    else: out.append(fix_text(p))
md2 = head + fix_notes(''.join(out))
open(sys.argv[3], 'w', encoding='utf-8').write(md2)
print('\n'.join(log)); print(f'# changes: {len(log)}', file=sys.stderr)
