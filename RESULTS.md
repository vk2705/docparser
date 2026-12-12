# Test run 1: MinerU vs Marker (2026-12-11, CPU only, 8 cores, no GPU)

Pipeline: PDF → Markdown (LaTeX math, HTML tables, images) → `tools/md2docx.sh` (pandoc 3.6.4 + `tools/html_tables.lua`) → DOCX with OMML.
Versions: MinerU 4.4.4 (`mineru-kit parse`, local, telemetry off), Marker 2.2.1 (local models, no `--use_llm`).
Outputs: `out/mineru_basic/`, `out/mineru_advanced/`, `out/marker/`, DOCX files in `out/docx/`.

## Time (wall clock, this machine)

| Sample | Pages | MinerU basic | MinerU advanced | Marker |
|---|---|---|---|---|
| sp31_scan_imageonly | 5 | 64 s | **921 s** | 16 s |
| sp31_scan_ocrlayer | 20 | 135 s | – | 23 s (`--strip_existing_ocr`) |
| kubsau_word_math | 10 | 66 s | – | 12 s |
| nngasu_gs_formulas | 10 | 98 s | – | 19 s |
| zabgu_eqeditor_formulas | 6 | 58 s | – | 13 s |
| kfu_formulas_graph | 11 | 46 s | – | 15 s |

The first MinerU run includes model loading; there is no warm-run timing yet.

## Quality

| | MinerU basic | MinerU advanced (VLM) | Marker |
|---|---|---|---|
| Russian text, scans | ❌ lost: the CPU OCR model has no Cyrillic | ✅ near perfect | ✅ near perfect |
| Russian text, born-digital | ✅ (from the text layer); ❌ zabgu (chose OCR) | not tested | ✅ |
| Display formulas → LaTeX | ✅ structure good, numbered | ✅ best; `сут` → `cyr` inside display formulas | ❌ on scans (parts lost, junk); ❌ born-digital Word math flattened into text |
| Merged table cells | ✅ HTML rowspan/colspan | ✅ | ❌ flattened to pipe tables |
| Figures / drawings | ✅ extracted (base64 in the .md) | not tested (sample has no figures) | ❌ **dropped silently**: no figures detected in any sample |
| Rotated landscape table page | ✅ | ✅ | ✅ |

## Findings checked against code or output
- MinerU 4.4.4 CPU (ONNX) OCR: `mineru/model/ocr/pp_ocr_v6_onnx.py` accepts only `ch` or `seal`; `ppocrv6_dict.txt` has 0 Cyrillic characters; `hybrid.py` hardcodes `lang="ch"`. The PyTorch OCR path has no Russian model either: `models_config.yml` lists only `ch` and `seal`, and every model uses the same `ppocrv6_dict.txt`. `language.py` still maps `ru` to `east_slavic`, but nothing behind that alias exists (corrected 2026-12-11; an earlier note said a Russian model existed).
- The scan's existing OCR text layer is junk for formulas (`Qc^ m`), so the text has to be re-recognised.
- Pandoc drops `\tag{n}`; `html_tables.lua` rewrites it to `\qquad (n)`. Pandoc also drops raw HTML tables unless they are re-parsed (also done in `html_tables.lua`, with `-markdown_in_html_blocks`).
- Leftover conversion failures (formula left as raw TeX in Word) come from Cyrillic misread inside math (`\tt c k o p o c r b`).

## Volume estimate (not measured at scale)
100 files × 200 pages = 20,000 pages.
- MinerU advanced on this CPU: ~184 s/page → ~1,000 hours. Not viable without a GPU.
- MinerU basic: ~5–10 s/page → 30–55 hours, but it loses Russian text on scans.

# Test run 2: MinerU 2.7.6, pipeline mode, Russian OCR (2026-12-12, same CPU)

Command: `mineru -b pipeline -l east_slavic -d cpu` (`tools/run_mineru2.sh`, env `envs/mineru2`). Output: `out/mineru2_eslav/`.
Russian model checked in the package: `eslav_PP-OCRv5_rec_infer.pth` + `ppocrv5_eslav_dict.txt` (76 Cyrillic characters).

| Sample | Pages | Time | s/page |
|---|---|---|---|
| sp31_scan_imageonly | 5 | 124 s | 25 |
| sp31_scan_ocrlayer | 20 | 282 s | 14 |
| kubsau_word_math | 10 | 123 s | 12 |
| nngasu_gs_formulas | 10 | 246 s | 25 |
| zabgu_eqeditor_formulas | 6 | 91 s | 15 |
| kfu_formulas_graph | 11 | 139 s | 13 |
| **Total** | **62** | **1005 s** | **~16** |

Each file run includes model loading, so long files may be somewhat faster per page (not measured).

Quality:
- Russian text: ✅ present in all samples, including scans and zabgu (which MinerU 4 basic lost). Scans have typical OCR slips: `Осутт` for `Qсут.m`, `e` for `где`, `в` for `β`.
- Formulas: ✅ structure good on born-digital PDFs. On scans they are weaker than MinerU 4 advanced: `ж` → `\infty`, formula numbers (1)–(4) lost, the brace in (4) broken. Units inside math get garbled (`кг/м³` → `\& / M^3`).
- Tables: ✅ merged cells kept, numbers right; `β` in cells lost (`\max`).
- Images: ✅ saved as separate files in `images/`, embedded in the DOCX.

DOCX step: OCR'd LaTeX contained old font switches (`\bf`, `\it`, `\cal`, `\tt`, `\em`, `\texttt`, `\textbf`) that pandoc rejects. `html_tables.lua` now strips them: formulas left as raw TeX in Word went from 33 to 8 (out of ~420). OMML equations went from 390 to 415. The 8 left are misread junk (`\varmathbb`) or a cut-off formula.

Volume estimate at ~16 s/page: 20,000 pages ≈ 89 hours ≈ 4 days of non-stop running on this server (vs ~43 days for MinerU 4 advanced).

## Test run 3 — MinerU 4 `advanced` on GPU (g6.xlarge, NVIDIA L4), real Drive files (2026-12-12)

Setup on `docparser-gpu`: env `~/dp/envs/mfull` = `mineru[full]==4.4.4` (vLLM 0.30, torch 2.13 cu130), torchaudio removed
(CUDA mismatch), `VLLM_USE_FLASHINFER_SAMPLER=0` (FlashInfer JIT fails against CUDA 13.2 headers), env bin on PATH (ninja).
Without vLLM, MinerU uses llama.cpp, which ran on CPU (GPU 0 %). Script: `tools/gpu_run.sh`. Output: `out/gpu_advanced/`.

| File | Pages | Wall s | of which engine start |
|---|---|---|---|
| sp31_scan_imageonly | 5 | 53 | ~27 s + ~15 s |
| sp129_2019_x | 9 | 154 | 128 s (first start, compile cache) |
| sp131_2020_x | 8 | 59 | 28 |
| sp16_2017_x (picture formulas) | 10 | 57 | 27 |
| sp31_2021_x | 10 | 55 | 27 |
| sp32_2018_x | 7 | 53 | 26 |
| sp27_2017_x (scan) | 8 | 56 | 26 |
| sp33_2012_x (scan) | 8 | 62 | 27 |
| sp45_2012_x (pure scan, no text layer) | 8 | 64 | 26 |
| sp49_2010_x (scan) | 6 | 54 | 27 |

Per page after start-up: ~2–4 s (short excerpts only; not yet measured on a full 100–200-page file).
Output on sp31_scan_imageonly is identical to the CPU `advanced` run (difflib ratio 1.0).

DOCX (after the html_tables.lua fix for `$…$` inside HTML table cells; before it sp131 had 0 equations, 74 raw-TeX leftovers):

| File | advanced OMML / raw TeX | MinerU 2.7.6 OMML / raw TeX |
|---|---|---|
| sp16 | 265 / 1 | 180 / 0 (but many are wrong, see below) |
| sp131 | 214 / 0 | 15 / 0 |
| sp32 | 82 / 0 | 73 / 3 |
| sp31_2021 | 64 / 0 | 34 / 0 |
| sp129 | 9 / 0 | 9 / 2 |
| sp45 / sp33 / sp27 (scans) | 108 / 89 / 147, 0 raw TeX | not run |

Checked by eye against page images:
- СП 16 p.45 (picture formulas): advanced (111) `N/(cφ_y A R_y γ_c) ≤ 1` and (112) `c = β/(1+α m_x)` correct with numbers;
  MinerU 2.7.6 gives `\vec N / (c\Phi_y … \mathfrak Y_c)`, `c = β'(1+∞_x)`, numbers lost.
- СП 45 appendix Д (pure scan): text, formulas Д.1/Д.2, table header merges correct. Slips: tag `(Д.1)` → `(Ⅱ.1)`,
  "подбабка" → "подбавка", spaced "Т а б л и ц а Д.1" → "Таблиц.1". Running header "СП 45.13330.2012" removed.

Defects of advanced seen:
- Table rows sometimes fused: several rows end up in one cell group (СП 16 table 20; СП 45 items 3/4) — the client's
  "hierarchy in tables" weak spot.
- Line breaks inside table cells dropped without a space: "опорныхраскосов", "Измерительный,каждый".
- Rarely, inline formulas inside a text-layer sentence are moved to its end (1 sentence in СП 16).

## Test run 4 — whole files on GPU (2026-12-12)

- First attempt: sp16 + sp45 + sp31 (457 pp) in one call. sp16 finished (151 pp, 220 s = 1.46 s/page). In sp31 the box hung
  in processing window 2 (pp 65–128): GPU 0 %, SSH dead, soft reboot ignored, force stop needed. Cause not proven
  (no persistent kernel journal); likely RAM (16 GB). Jobs now run under `systemd-run -p MemoryMax=12G` (tools/gpu_one.sh)
  with a 5-minute watchdog on the main server (tools/gpu_watch.sh: stops on done / 2 failed checks / 2 h).
- sp33 (28 pp scan): 124 s incl. ~40 s start; min free RAM 7.9 GB.
- Review (tools/suspects.py + page images): confirmed defects — table rows fused with numbers glued ("1,41,31,21,0",
  СП 33 p.9/11; СП 16 4 places); invented number tables for charts inside <details> (removed by tools/cleanup_md.py);
  running headers leaked on scans (8× in СП 33, removed by cleanup_md.py); small inline picture formulas dropped or moved
  to sentence end (~25 places in СП 16, confirmed p.13).
- Deliverables: deliverables/2026-12-12/<file>/{.docx,.md,images/,ПРОВЕРКА.md}, zip alongside.
