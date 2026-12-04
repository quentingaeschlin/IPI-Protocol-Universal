#show: doc => house(
$if(title)$
  title: [$title$],
$endif$
$if(subtitle)$
  subtitle: [$subtitle$],
$endif$
$if(house.kicker)$
  kicker: [$house.kicker$],
$endif$
$if(house.tagline)$
  tagline: [$house.tagline$],
$endif$
$if(house.footer)$
  footer: [$house.footer$],
$endif$
  meta: ($for(house.meta)$([$it.label$], [$it.value$]),$endfor$),
$if(lang)$
  lang: "$lang$",
$endif$
  toc: $if(toc)$true$else$false$endif$,
  numbered: $if(house.numbered)$true$else$false$endif$,
  doc,
)
