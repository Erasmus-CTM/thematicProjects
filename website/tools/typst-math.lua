-- PDF (Typst) only: two fixes so that every page can also be built as PDF.
-- 1. A pandoc bug in LaTeX -> Typst math.
-- After a closing bracket, a one-token exponent or index is glued to what follows:
--   (A\mathbf{x})^\top A   ->  ^topA      [1,0]^T\in   ->  ^Tin      (Typst: "unknown variable")
-- Writing it as ^{\top}{} makes pandoc keep the space. The web pages are not touched.
if not quarto.doc.is_format("typst") then
  return {}
end

local function fix(s)
  s = s:gsub("([%)%]])([%^_])(\\%a+)", "%1%2{%3}{}")
  s = s:gsub("([%)%]])([%^_])(%w)", "%1%2{%3}{}")
  return s
end

return {
  Math = function(el)
    el.text = fix(el.text)
    return el
  end,
  -- Links to the glossary boxes of the DTU projects (#term-...): their headings sit
  -- in a callout, where the PDF has no label for them. Keep the text, drop the link.
  Link = function(el)
    if el.target:match("^#term%-") then
      return el.content
    end
  end
}
