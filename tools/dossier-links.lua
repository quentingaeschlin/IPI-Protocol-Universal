-- The print dossier (#27, #34). Runs on dossier.qmd only; the .md files for GitHub never see it.
--
-- A link to another file of the repository means nothing on paper, so it keeps its text and loses its target.
-- Web links stay.
function Link(el)
  if el.target:match("^https?://") or el.target:match("^mailto:") then
    return el
  end
  return el.content
end

-- A reference to a labelled heading prints its section and its page: "Section 4.2, page 12", "Annex C.5, page 31".
-- Written here, before Quarto's own cross-references, which would name every heading a Section.
function Cite(el)
  local refs = {}
  for _, citation in ipairs(el.citations) do
    if not citation.id:match("^sec%-") then
      return nil
    end
    refs[#refs + 1] = "#house-see(<" .. citation.id .. ">)"
  end
  return pandoc.RawInline("typst", table.concat(refs, "; "))
end

-- The house style writes its quotes and tables as Typst before this filter runs, so a reference inside one
-- arrives as Pandoc's citation: the same rewrite, on the raw Typst.
local function see(text)
  return (text:gsub("#cite%(<(sec%-[%w_%-]+)>[^)]*%)", "#house-see(<%1>)"))
end

function RawBlock(el)
  if el.format == "typst" then
    el.text = see(el.text)
    return el
  end
end

function RawInline(el)
  if el.format == "typst" then
    el.text = see(el.text)
    return el
  end
end

-- The whitepaper's sections are the dossier's 1, 2, 3: its title is the dossier's own, so each heading moves up
-- one level.
local function whitepaper(div)
  return div.content:walk({
    Header = function(h)
      if h.level > 1 then
        h.level = h.level - 1
      end
      return h
    end,
  })
end

-- The annexes are lettered A, B, C (house 1.2.0), and each starts on a new page.
local function annexes(div)
  local blocks = { pandoc.RawBlock("typst", "#show: house-annexes") }
  local first = true
  for _, block in ipairs(div.content) do
    if block.t == "Header" and block.level == 1 then
      if not first then
        blocks[#blocks + 1] = pandoc.RawBlock("typst", "#pagebreak(weak: true)")
      end
      first = false
    end
    blocks[#blocks + 1] = block
  end
  return blocks
end

function Div(div)
  if div.classes:includes("whitepaper") then
    return whitepaper(div)
  end
  if div.classes:includes("annexes") then
    return annexes(div)
  end
end
