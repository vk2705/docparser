"""Check a converted Markdown against the PDF's own text layer (only for born-digital PDFs).
Compares every word (3+ letters) and every number as multisets: what the PDF has that the Markdown lost,
and what the Markdown has that the PDF never had (misreads, glued cells). Each finding gets the PDF pages
where the token occurs, so it can be checked against the page image.
Usage: compare_textlayer.py pdftext.txt file.md   (pdftext.txt: text per page, split by '=====PAGE n=====')"""
import collections, re, sys

WORD = re.compile(r'[А-Яа-яЁёA-Za-z]{3,}')
NUM = re.compile(r'(?<![\d,])\d+(?:,\d+)?(?![\d,])')

def norm(t):
    t = t.replace('\r', '')
    # pdfium writes U+FFFE for a hyphen: at a line end it is a word break (drop it), inside a line it is a
    # compound word's hyphen ("объемно-планировочным", keep it as "-").
    t = re.sub(r'[\ufffe\u00ad\x02]\n', '', t)
    t = re.sub(r'[\ufffe\x02]', '-', t)
    t = re.sub(r'(\w)-\n(\w)', r'\1-\2', t)         # hard hyphen at the line end = compound word, keep it
    t = t.replace('\u00ad', '').replace('\ufffe', '').replace('\x02', '')
    return t

def tokens(t):
    t = norm(t).replace('ё', 'е').replace('Ё', 'Е')
    return [w.lower() for w in WORD.findall(t)], NUM.findall(t)

pages = re.split(r'=====PAGE (\d+)=====', open(sys.argv[1], encoding='utf-8').read())
word_pages, num_pages = collections.defaultdict(set), collections.defaultdict(set)
pw, pn = collections.Counter(), collections.Counter()
for k in range(1, len(pages), 2):
    p = int(pages[k]); w, n = tokens(pages[k + 1])
    pw.update(w); pn.update(n)
    for x in w: word_pages[x].add(p)
    for x in n: num_pages[x].add(p)

md = open(sys.argv[2], encoding='utf-8').read()
md = re.sub(r'!\[[^\]]*\]\([^)]*\)', ' ', md)                # image links
md = re.sub(r'<[^>]+>', ' ', md)                             # html tags
def unspace_math(m):
    # MinerU spaces out digits inside math: "0 , 7 5" -> "0,75". Only inside math: in plain text
    # "7, 8 и 9" must stay three numbers.
    s = re.sub(r'\\(mathrm|text|operatorname|mathbf|mathit)\s*', '', m.group(0))
    s = re.sub(r'\\[A-Za-z]+', ' ', s)
    s = re.sub(r'(?<=\d) (?=[\d,])', '', s)
    return re.sub(r'(?<=\d,) (?=\d)', '', s)
md = re.sub(r'\$\$.*?\$\$|\$[^$]+\$', unspace_math, md, flags=re.S)
mw, mn = tokens(md)
mw, mn = collections.Counter(mw), collections.Counter(mn)

def report(title, a, b, where, limit):
    lost = {k: a[k] - b.get(k, 0) for k in a if a[k] > b.get(k, 0)}
    extra = {k: b[k] - a.get(k, 0) for k in b if b[k] > a.get(k, 0)}
    print(f'## {title}: PDF {sum(a.values())}, MD {sum(b.values())}; lost {sum(lost.values())}, extra {sum(extra.values())}')
    print('### lost (in PDF, not in MD) — token ×count [pages]')
    for k, c in sorted(lost.items(), key=lambda kv: -kv[1])[:limit]:
        print(f'{k} ×{c} {sorted(where[k])[:8]}')
    print('### extra (in MD, not in PDF) — token ×count')
    for k, c in sorted(extra.items(), key=lambda kv: -kv[1])[:limit]:
        print(f'{k} ×{c}')
    print()

lim = int(sys.argv[3]) if len(sys.argv) > 3 else 80
report('words', pw, mw, word_pages, lim)
report('numbers', pn, mn, num_pages, lim)
