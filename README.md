# docparser

Bulk conversion of Russian construction standards (СП/СНиП, 100–400 pages each, scans and born-digital PDFs)
into DOCX with editable tables and native Word equations (OMML).

Pipeline: **PDF → MinerU 4 `advanced` (GPU) → Markdown + images → cleanup → pandoc → DOCX**, then an automated
review that flags suspicious spots for checking against page images.

## Layout
| Path | What |
|---|---|
| `RESULTS.md` | All test runs: tools compared, speed, defects found and verified |
| `samples/README.md` | Where the sample PDFs come from (PDFs themselves are not in git) |
| `tools/md2docx.sh` + `tools/html_tables.lua` | Markdown → DOCX: HTML tables with merges, `$…$` in cells, `\tag`, OCR font switches |
| `tools/cleanup_md.py` | Drops running headers and MinerU's invented chart tables (`<details>`) |
| `tools/extract_images.py` | base64 images in MinerU Markdown → `images/` files |
| `tools/suspects.py` | Flags glued table numbers, lost inline formulas, header leaks, Latin look-alikes |
| `tools/docx_stats.py` | Counts equations, leftover raw TeX, tables, merged cells, images in a DOCX |
| `tools/gpu_*.sh` | GPU box: batch runner (12 GB RAM cap), 5-minute watchdog on the main server |
| `tools/pdfinfo.py`, `triage_dir.py`, `pagescan.py` | PDF triage: scan vs text layer, picture formulas |
| `tools/run_*.sh`, `make_excerpts.py` | Earlier CPU test runs (MinerU 2.7.6 / 4 basic, Marker) |

## Setup (GPU box, Ubuntu 22.04 DLAMI, NVIDIA L4)
```
uv venv -p 3.11 envs/mfull
VIRTUAL_ENV=envs/mfull uv pip install "mineru[full]==4.4.4" --extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match
VIRTUAL_ENV=envs/mfull uv pip uninstall torchaudio      # CUDA build mismatch breaks vLLM import
export PATH=envs/mfull/bin:$PATH VLLM_USE_FLASHINFER_SAMPLER=0 MINERU_TELEMETRY_DISABLED=1
mineru-kit parse file.pdf -o out/ --tier advanced [--ocr-mode ocr]
```
pandoc 3.6.4 static binary goes to `tools/bin/pandoc`.

Documents never leave the machines: no `--remote`, telemetry off.
