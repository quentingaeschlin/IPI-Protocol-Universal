-- Sends tables, boxes and captions through the house template's functions, so every document shares one look.
local function typst(blocks)
  return (pandoc.write(pandoc.Pandoc(blocks), "typst", {wrap_text = "none"}):gsub("%s+$", ""))
end

local function cell(c)
  local blocks = c.contents
  local hl = false
  if #blocks == 1 and blocks[1].t == "Plain" and #blocks[1].content == 1
     and blocks[1].content[1].t == "Span" and blocks[1].content[1].classes:includes("hl") then
    hl = true
    blocks = { pandoc.Plain(blocks[1].content[1].content) }
  end
  return "(hl: " .. tostring(hl) .. ", body: [" .. typst(blocks) .. "])"
end

local function row(r)
  local cells = {}
  for _, c in ipairs(r.cells) do cells[#cells + 1] = cell(c) end
  return "(" .. table.concat(cells, ", ") .. ",)"
end

function Table(tbl)
  local head = {}
  for _, r in ipairs(tbl.head.rows) do head[#head + 1] = row(r) end
  local body = {}
  for _, b in ipairs(tbl.bodies) do
    for _, r in ipairs(b.body) do body[#body + 1] = row(r) end
  end
  local longest = {}
  for _, r in ipairs(tbl.head.rows) do
    for j, c in ipairs(r.cells) do longest[j] = math.max(longest[j] or 0, #pandoc.utils.stringify(c.contents)) end
  end
  for _, b in ipairs(tbl.bodies) do
    for _, r in ipairs(b.body) do
      for j, c in ipairs(r.cells) do longest[j] = math.max(longest[j] or 0, #pandoc.utils.stringify(c.contents)) end
    end
  end
  local widths = {}
  for j, n in ipairs(longest) do widths[j] = string.format("%.1ffr", math.sqrt(math.max(n, 6))) end
  local caption = typst(tbl.caption.long)
  local call = "#house-table(head: (" .. table.concat(head, ", ") .. ",), rows: (" .. table.concat(body, ", ")
    .. ",), widths: (" .. table.concat(widths, ", ") .. ",), caption: " .. (caption ~= "" and ("[" .. caption .. "]") or "none") .. ")"
  return pandoc.RawBlock("typst", call)
end

function Div(div)
  if div.classes:includes("keybox") then
    local title = div.attributes.title or ""
    return pandoc.RawBlock("typst", "#house-keybox(title: [" .. title .. "])[\n" .. typst(div.content) .. "\n]")
  end
end

-- The attribution keeps its formatting: a title in it stays in italics (1.1.1).
local function attribution(para)
  local inlines = pandoc.List(para.content)
  local rest = inlines[1].text:gsub("^—%s*", "")
  if rest == "" then inlines:remove(1) else inlines[1] = pandoc.Str(rest) end
  while #inlines > 0 and (inlines[1].t == "Space" or inlines[1].t == "SoftBreak") do inlines:remove(1) end
  return typst({ pandoc.Plain(inlines) })
end

function BlockQuote(q)
  local blocks = q.content
  local by = nil
  local last = blocks[#blocks]
  if #blocks > 1 and last.t == "Para" and last.content[1].t == "Str" and last.content[1].text:match("^—") then
    by = attribution(last)
    blocks = pandoc.List({ table.unpack(blocks, 1, #blocks - 1) })
  end
  return pandoc.RawBlock("typst", "#house-quote(by: " .. (by and ("[" .. by .. "]") or "none") .. ")[\n" .. typst(blocks) .. "\n]")
end
