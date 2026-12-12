-- Markdown from PDF parsers keeps complex tables (rowspan/colspan) as raw HTML.
-- The DOCX writer silently drops raw HTML, so re-parse those blocks into real pandoc tables.

-- Pandoc's TeX→OMML conversion drops \tag{n}, which loses the formula numbers "(1)", "(2)"...
-- Keep them as visible text at the end of the equation.
-- OCR'd LaTeX often contains old font switches (\bf, \it, \cal, \tt, \em, \sc, \rm) and
-- text-mode commands (\textbf, \texttt, \textrm, \textsuperscript) that pandoc's TeX→OMML
-- converter rejects (the formula then stays raw TeX). They only change the font, so simplify them.
local function clean_math(s)
  s = s:gsub('\\tag%*?%s*{([^}]*)}', '\\qquad (%1)')
  s = s:gsub('\\text[bt][ft]%s*{', '\\text{')      -- \textbf{ / \texttt{ -> \text{
  s = s:gsub('\\textrm%s*{', '\\text{')
  s = s:gsub('\\textsuperscript%s*{', '^{')
  s = s:gsub('\\textsubscript%s*{', '_{')
  for _, sw in ipairs({'bf', 'it', 'cal', 'tt', 'em', 'sc', 'rm', 'sf'}) do
    s = s:gsub('\\' .. sw .. '%f[^%a]', '')         -- whole command only (not \item, \bfseries)
  end
  return s
end

local function keep_tags(m)
  local t = clean_math(m.text)
  if t ~= m.text then m.text = t; return m end
end

-- The HTML reader leaves "$...$" inside table cells as plain text; re-read such cells as
-- markdown so the formulas become real equations.
local function cell_math(b)
  local s = pandoc.utils.stringify(b)
  if s:find('%$') then
    local doc = pandoc.read(s, 'markdown+tex_math_dollars')
    if #doc.blocks == 1 and doc.blocks[1].content then
      b.content = doc.blocks[1].content
      return b
    end
  end
end

local function convert(raw)
  if raw.format:match('html') and raw.text:match('<table') then
    local blocks = pandoc.read(raw.text, 'html').blocks
    -- Inline filters already ran before this block filter, so clean the new math here.
    blocks = blocks:walk({ Plain = cell_math, Para = cell_math })
    return blocks:walk({ Math = keep_tags })
  end
end

return { { RawBlock = convert, Math = keep_tags } }
