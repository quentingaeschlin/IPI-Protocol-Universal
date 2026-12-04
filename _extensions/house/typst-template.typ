// The socle house style: Libertinus Serif for reading, Libertinus Sans for structure.
#let house-serif = "Libertinus Serif"
#let house-sans = "Libertinus Sans"
#let house-navy = rgb("#1A3A5C")
#let house-mid = rgb("#2E6DA4")
#let house-gold = rgb("#C89A28")
#let house-tint = rgb("#D6E8F5")
#let house-zebra = rgb("#F4F8FC")
#let house-box = rgb("#EEF4FA")
#let house-grey = rgb("#5F6B76")
#let house-ink = rgb("#1F2328")

#let house-table(head: (), rows: (), widths: auto, caption: none) = {
  let cells = ()
  for r in head {
    for c in r {
      cells.push(table.cell(fill: house-navy, text(fill: white, weight: "bold", c.body)))
    }
  }
  let body = ()
  for (i, r) in rows.enumerate() {
    for (j, c) in r.enumerate() {
      let fill = if c.hl { house-tint } else if calc.odd(i) { house-zebra } else { none }
      body.push(table.cell(fill: fill, if j == 0 { text(weight: "bold", c.body) } else { c.body }))
    }
  }
  let n = if head.len() > 0 { head.at(0).len() } else { rows.at(0).len() }
  figure(
    kind: table,
    supplement: [Table],
    numbering: "1",
    caption: caption,
    {
      set text(font: house-sans, size: 8.6pt, hyphenate: false)
      set par(justify: false, leading: 0.5em)
      table(
        columns: if widths == auto { (1fr,) * n } else { widths },
        inset: (x: 6pt, y: 5.5pt),
        align: left + horizon,
        stroke: (x, y) => (bottom: 0.4pt + rgb("#C9D6E3")),
        table.header(..cells),
        ..body,
      )
    },
  )
}

#let house-keybox(title: none, body) = block(
  width: 100%,
  fill: house-box,
  inset: (x: 16pt, top: 13pt, bottom: 14pt),
  stroke: (left: 3pt + house-navy),
  breakable: false,
  above: 1.6em,
  below: 1.6em,
)[
  #text(font: house-sans, size: 8.5pt, weight: "bold", fill: house-navy, tracking: 0.12em, upper(title))
  #v(2pt)
  #set text(size: 10pt, hyphenate: false)
  #set par(justify: false)
  #set list(marker: text(fill: house-navy, sym.arrow.r), body-indent: 0.7em, spacing: 0.75em)
  #body
]

#let house-quote(by: none, body) = block(
  inset: (left: 18pt, right: 30pt, y: 3pt),
  stroke: (left: 1.6pt + house-gold),
  above: 1.6em,
  below: 1.6em,
)[
  #set text(style: "italic", size: 11.5pt, fill: house-navy, hyphenate: false)
  #set par(justify: false, leading: 0.6em)
  #body
  #if by != none {
    v(-2pt)
    text(font: house-sans, style: "normal", size: 8.5pt, fill: house-grey, [— #by])
  }
]

// A numbered heading shows its number before its text (1.2.0).
#let house-heading-text(it) = if it.numbering == none { it.body } else {
  [#context counter(heading).display(it.numbering)#h(0.55em)#it.body]
}

// `#show: house-annexes` before the first annex: a new page, then A, A.1, B, named Annex in references (1.2.0).
#let house-annexes(body) = {
  pagebreak(weak: true)
  counter(heading).update(0)
  set heading(numbering: "A.1", supplement: [Annex])
  body
}

// A reference as its section and its page: "Section 4.2, page 12" (1.2.0).
#let house-see(target) = [#ref(target), #ref(target, form: "page")]

#let house(
  title: none,
  subtitle: none,
  kicker: none,
  tagline: none,
  footer: none,
  meta: (),
  lang: "en",
  toc: false,
  numbered: false,
  doc,
) = {
  set document(title: title)
  let (language, region) = if "-" in lang { lang.split("-").slice(0, 2) } else { (lang, none) }
  set text(font: house-serif, size: 10.5pt, lang: lower(language), region: if region == none { none } else { upper(region) },
           fill: house-ink, hyphenate: true, number-type: "old-style")
  set par(justify: true, leading: 0.68em, spacing: 1.05em)
  set page(
    paper: "a4",
    margin: (top: 26mm, bottom: 27mm, x: 27mm),
    footer: context {
      set text(font: house-sans, size: 7.8pt, fill: house-grey, number-type: "lining")
      line(length: 100%, stroke: 0.4pt + rgb("#C9D6E3"))
      v(-4pt)
      grid(columns: (1fr, auto), footer, counter(page).display())
    },
  )
  set list(marker: text(fill: house-gold, sym.bullet), indent: 0.4em, body-indent: 0.6em, spacing: 0.8em)
  set enum(indent: 0.2em, body-indent: 0.6em, spacing: 0.8em)
  show strong: set text(weight: "bold")
  set heading(numbering: if numbered { "1.1" } else { none }, supplement: [Section])

  show heading: set text(font: house-sans, fill: house-navy, number-type: "lining", hyphenate: false)
  show heading: set par(justify: false)
  show heading.where(level: 1): it => {
    v(14mm, weak: true)
    block(sticky: true, below: 14pt)[
      // 18pt: at 21pt a chapter title of 45 characters ran on to a second line (1.1.2).
      #block(below: 7pt, text(size: 18pt, weight: "bold", house-heading-text(it)))
      #line(length: 22mm, stroke: 1.8pt + house-gold)
    ]
  }
  show heading.where(level: 2): it => block(sticky: true, above: 1.9em, below: 0.85em, text(size: 13pt, weight: "bold", house-heading-text(it)))
  show heading.where(level: 3): it => block(sticky: true, above: 1.5em, below: 0.7em, text(size: 10.8pt, weight: "bold", fill: house-mid, house-heading-text(it)))

  show figure.where(kind: table): set figure.caption(position: top)
  // A table starts under its lead-in and runs on to the next page, its header repeated (1.1.1).
  show figure.where(kind: table): set block(breakable: true)
  set figure.caption(separator: [. ])
  show figure.caption: it => block(below: 7pt, width: 100%,
    align(left, text(font: house-sans, size: 8pt, style: "italic", fill: house-grey, hyphenate: false, it)))
  show figure: set block(above: 1.6em, below: 1.8em)

  page(margin: (x: 0pt, top: 0pt, bottom: 0pt), footer: none)[
    #block(width: 100%, height: 64mm, fill: house-navy, inset: (x: 27mm, bottom: 13mm), below: 0pt,
      align(bottom, text(font: house-sans, size: 9.5pt, weight: "bold", tracking: 0.3em, fill: white, upper(kicker))))
    #block(width: 100%, height: 2.2mm, fill: house-gold, above: 0pt)
    #pad(x: 27mm, top: 30mm)[
      #set par(justify: false)
      #set text(hyphenate: false)
      #text(font: house-sans, size: 31pt, weight: "bold", fill: house-navy, title)
      #v(8pt)
      #text(font: house-sans, size: 15pt, fill: house-mid, subtitle)
      #v(22pt)
      #text(size: 13pt, style: "italic", fill: house-grey, tagline)
    ]
    #place(bottom + left, dx: 27mm, dy: -24mm,
      grid(columns: (auto, auto), column-gutter: 14pt, row-gutter: 7pt,
        ..meta.map(((k, v)) => (text(font: house-sans, size: 8.5pt, weight: "bold", fill: house-navy, k),
                                text(font: house-sans, size: 8.5pt, fill: house-ink, v))).flatten()))
  ]
  counter(page).update(1)
  if toc {
    page(footer: none)[
      #v(8mm)
      #text(font: house-sans, size: 18pt, weight: "bold", fill: house-navy)[Contents]
      #v(7pt)
      #line(length: 22mm, stroke: 1.8pt + house-gold)
      #v(16pt)
      #set text(font: house-sans, size: 9.2pt, hyphenate: false)
      #set par(leading: 0.55em)
      #show outline.entry.where(level: 1): it => { v(3pt); strong(it) }
      #outline(title: none, depth: 2, indent: 1.2em)
    ]
    counter(page).update(1)
  }
  doc
}
