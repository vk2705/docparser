#!/usr/bin/env bash
# Usage: md2docx.sh input.md output.docx  — LaTeX math becomes OMML (native Word equations).
set -euo pipefail
in=$1; out=$2
dir=$(cd "$(dirname "$in")" && pwd)
/home/ec2-user/docparser/tools/bin/pandoc "$in" \
  -f markdown+tex_math_dollars+raw_html-markdown_in_html_blocks-implicit_figures \
  -t docx --lua-filter /home/ec2-user/docparser/tools/html_tables.lua \
  --resource-path "$dir" -o "$out"
