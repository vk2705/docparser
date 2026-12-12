# Test samples

Full source PDFs are in `raw/`. Excerpts are cut by `tools/make_excerpts.py`.

| File | Pages | PDF type | What it tests |
|---|---|---|---|
| sp31_scan_ocrlayer.pdf | 20 | 300-dpi scan + OCR text layer (bad: formulas become junk such as `Qc^ m`) | Real scan; formulas (2)–(4) on p8; rotated landscape Table 2 with merged cells on p9; many tables |
| sp31_scan_imageonly.pdf | 5 | Image only, no text (**made by us** by rasterizing SP31 pp 8–12) | Raw scan with no text layer |
| kubsau_word_math.pdf | 10 | Born-digital, Word 2010; math as Unicode glyphs | Vector drawings, merged-header table (p2), display formulas |
| nngasu_gs_formulas.pdf | 10 | Born-digital, Ghostscript | Formulas as positioned text pieces, figures with captions |
| zabgu_eqeditor_formulas.pdf | 6 | Born-digital, Word 2016; old Equation Editor (Symbol font) | Formulas whose text extracts as scattered junk; table with drawings inside cells (p4) |
| kfu_formulas_graph.pdf | 11 | Born-digital, Word 2010 | Formulas, a small x–y curve graph (p9 = source p64) |

Sources:
- СП 31.13330.2012 — https://files.stroyinf.ru/Data2/1/4293801/4293801307.pdf
- КубГАУ, Гидравлика — https://www.kubsau.ru/upload/iblock/188/188c6a73d2415bb2e396d037d8fb8832.pdf
- ННГАСУ, гидравлика — https://bibl.nngasu.ru/electronicresources/uch-metod/hydraulics/842954.pdf
- ЗабГУ, Практикум по гидравлике — work.zabgu.ru (see `raw/zabgu_praktikum.pdf`)
- КФУ, Гидравлика ч.2 — https://kpfu.ru/staff_files/F838930680/Posobie2_KFU.pdf

Not covered yet: a real data chart (axes and numbers) and an original scan with no text layer.

## Real scans added by user (2026-12-12)
- drive_scans/sp45_2012_x.pdf — СП 45.13330.2012 pp 61,73,117,121,122,123,125,126 (pure image scan, no text layer; big tables, graph, appendix formulas)
- drive_scans/sp49_2010_x.pdf — СП 49.13330.2010 pp 15–17, 33–35 (scan + OCR layer; tables)
