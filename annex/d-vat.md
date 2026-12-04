<!-- Generated from d-vat.qmd by `quarto render`: edit the .qmd, not this file. -->

# From score to VAT, with revenue neutrality

This annex details how a state turns scores into VAT rates ([From score to VAT rate](../whitepaper.md#from-score-to-vat-rate)) and how it keeps its receipts where they are ([Revenue neutrality](../whitepaper.md#revenue-neutrality)). Throughout, the rates above a state's nominal rate are projections, and the sales volumes are mock-ups made for the simulation.

## IPI bins and the ladder

The score runs from 0 to 200, with 100 at the mean of the product's own cohort. A state divides that scale into IPI bins and maps each bin to a rung of its VAT ladder. The IPI is the measuring rod; the bins, the thresholds and the rates are the state's.

At today's rates, each rate is tied to a kind of good (in France, the lists in CGI art. 278-0 bis, 278 bis, 279 and 281 quater), so every product of a kind pays one nominal rate: all T-shirts pay 20 % in France and 8.1 % in Switzerland. With rates by IPI bin, a product's rate follows its bin. A state keeps the rates it already has below the nominal for its best products, keeps the nominal in the middle, and adds one or two rates above it for the worst, so that the malus pays for the bonus. Two T-shirts can then sit at 10 % and 35 % in the same shop.

| State | Rates the state has today | FMO ladder in this repository (nominal starred) | Design shape (IPI upper bounds) |
| :--- | :--- | :--- | :--- |
| France (`data/state_fr.json`) | 2.1 %, 5.5 %, 10 %, 20 % (CGI art. 278–281, 2026) | 2.1 / 5.5 / 10 / 20\* / 25 / 35 % | 50 / 80 / 100 / 120 / 150 / 200 |
| Switzerland (`data/state_ch.json`) | 2.6 %, 3.8 %, 8.1 % (MWSTG, since 1 January 2024) | 2.6 / 3.8 / 8.1\* / 12 / 20 % | 60 / 100 / 125 / 160 / 200 |
| Fictive state A (`data/state_fictive_5bins.json`) | none, a mock-up | 0 / 5 / 10\* / 18 / 25 % | 60 / 100 / 130 / 165 / 200 |
| Fictive state B (`data/state_fictive_7bins.json`) | none, a mock-up, stretched on purpose | 0 / 2 / 7 / 15 / 22\* / 35 / 50 % | 30 / 55 / 80 / 100 / 125 / 160 / 200 |
| Fictive state C (`data/state_fictive_open_top.json`) | none, a mock-up: state A with an open top tier | 0 / 5 / 10\* / 18 / 25 %, then +10 points per doubling of the impact, up to 95 % ([The open top rung](#the-open-top-rung)) | 60 / 100 / 130 / 165 / 200 |

Each state starts from a design shape of thresholds of its own choosing; the thresholds in force are that shape slid for revenue neutrality ([Revenue neutrality](#revenue-neutrality)), one set per state and per product category.

### The France example

France keeps the four rates it has and adds two projected ones (`data/state_fr.json`). Its thresholds, solved for the T-shirt cohort:

| IPI bin | VAT rate |
| :--------------- | :----------------- |
| up to 44.5 | 2.1 % |
| 44.5 to 71.2 | 5.5 % |
| 71.2 to 89.0 | 10 % |
| 89.0 to 106.8 | 20 % (nominal) |
| 106.8 to 133.6 | 25 % (projected) |
| 133.6 to 200 | 35 % (projected) |

The four lower rates are France's real ones. The two above the nominal are projected, and applying any of the six by score is the proposal ([What exists today, and what is the proposal](#what-exists-today-and-what-is-the-proposal)).

## What exists today, and what is the proposal

- Applying a VAT rate by an environmental score, rather than by kind of good, is the proposal. In the EU it needs the VAT Directive to allow it, and that is what this Protocol argues for.
- Rates above a state's nominal are not VAT anywhere today. In the EU a member state applies one standard rate, the same for goods and services (VAT Directive, Art. 96), of at least 15 % and with no ceiling (Art. 97); below it, at most two reduced rates of at least 5 % on Annex III goods, plus one rate below 5 % and one zero rate on at most seven Annex III points (Art. 98, as amended by Directive (EU) 2022/542), with older rates kept under the derogations of Art. 105a. A ladder of five to seven rates keyed to a score touches the rate structure, the Annex III logic and the derogation regime at once: a large change to the Directive, not a tweak. The Protocol's code shows the arithmetic, not a legal route.
- Applying the IPI to a state's existing rates alone, with the nominal as the top bin, is not modelled: every product below the nominal gets a cut, nothing pays more, and receipts can only fall.
- A rate below 0 %, a subsidy paid at the till, exists nowhere today. The best rate a product can get is the state's lowest, or 0 % where a state has one.

## Revenue neutrality

A state's receipts by IPI bin equal its receipts at today's rates when the products moved above the nominal pay for those moved below it. Neutrality is a property of the thresholds a state chooses, not of the IPI, and it needs bins above the nominal rate. On the same products and the same sales, with $S_i$ the units sold and $P_i$ the pre-VAT price of product $i$:

$$\sum_i S_i \, P_i \, \mathit{VAT}_{\mathrm{nominal}} = \sum_i S_i \, P_i \, \mathit{VAT}_{\mathrm{bin}(\mathit{IPI}_i)}$$

### Solving the thresholds

Infinitely many sets of thresholds satisfy the equation, which is what makes the bins a state's instrument: it can set them for neutrality, for more income or for less, and anyone can check which by computing the receipts on the published thresholds. The Protocol's code picks one set in a fixed way. It multiplies every bound of the state's design shape but the last by one factor k, and searches k until receipts by IPI bin reach the target, 1.0 times receipts at today's rates for neutrality. Receipts move in steps, one product at a time, so the result lands on the nearest step and the residual is reported. One set is solved per state and per product category, so each cohort is neutral and so is their union.

No EU source publishes sales volumes per product. The volumes here are mock-ups, drawn independently of the IPI; a state tuning its bins brings its own. Fictive state B, a mock-up with 7 bins (`data/state_fictive_7bins.json`), solved for the same T-shirt cohort as France:

| IPI bin | VAT rate |
| :--------------- | :--------------- |
| up to 30.1 | 0 % |
| 30.1 to 55.2 | 2 % |
| 55.2 to 80.4 | 7 % |
| 80.4 to 100.4 | 15 % |
| 100.4 to 125.5 | 22 % (nominal) |
| 125.5 to 160.7 | 35 % |
| 160.7 to 200 | 50 % |

### Simulation: five states, three cohorts

For each state, the simulation gives every IPI bin's range, VAT rate, number of products, mean pre-VAT price, units sold and receipts, then the receipts at today's rates, by IPI bin, and the gap between them. The T-shirt cohort of 102 products (the two of [The T-shirt case](../annex/e-textile.md#the-t-shirt-case) plus 100 synthetic ones around the EU's representative T-shirt):

| Product Name | IPI | Net (HT) | Shelf price, France | Shelf price, fictive B |
| :--- | :--- | :--- | :--- | :--- |
| Circular-Local T-Shirt | 72.36 | €18.04 | €19.84 (10 %) | €19.30 (7 %) |
| Linear-Global T-Shirt | 138.76 | €18.04 | €24.35 (35 %) | €24.35 (35 %) |

**For the shopper.** Both shirts cost €18.04 before VAT, the median of the cohort. France moves them 25 VAT points apart: today both sell at €21.65; under the IPI, at €19.84 and €24.35, €4.51 apart. The step from 10 % to 35 % is worth 22.7 % (1.35 / 1.1, [The break-even premium](#the-break-even-premium)): up to that higher pre-VAT cost, the cleaner shirt still wins at the till. Above it, the IPI shifts the margin, and the market share with it, without making the cleaner product the cheapest.

**For the state.** The gap between receipts by IPI bin and receipts at today's rates, per state and cohort:

| Cohort | France | Switzerland | Fictive A (5 bins) | Fictive B (7 bins) | Fictive C (open top) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| T-shirts (C14.14.30) | -0.1 % | +0.1 % | +0.2 % | 0.0 % | 0.0 % |
| Diamonds (C32.12.11) | +0.1 % | -0.4 % | +0.2 % | +0.1 % | +0.2 % |
| E-bike batteries (C27.20.23) | -0.2 % | +0.7 % | 0.0 % | +0.1 % | -0.8 % |

All 15 pairs are within ±0.8 % of neutral. The residual is the step of one product in a cohort of 102, and it shrinks as cohorts grow. The factor k lands between 0.890 and 1.004 across the pairs. For France and the T-shirts, receipts are €17,321,411.27 at today's rates and €17,308,543.87 by IPI bin.

![Five panels, one per state. In each, one bar per IPI bin of the T-shirt cohort: the bins below the nominal rate lose receipts (blue bars below zero), the bins above it gain them (orange bars above zero), and the two sides cancel, so the gap to neutrality written on each panel is within a fraction of a percent.](../figures/receipts_C14_14_30.svg)

*Where the receipts move, T-shirts, by IPI bin: receipts by IPI bin minus receipts at today's rates, for the T-shirts in each bin; the bars of a panel sum to the state's gap to neutrality.*

![Five panels, one per state. In each, one bar per IPI bin of the diamond cohort: the bins below the nominal rate lose receipts (blue bars below zero), the bins above it gain them (orange bars above zero), and the two sides cancel, so the gap to neutrality written on each panel is within a fraction of a percent.](../figures/receipts_C32_12_11.svg)

*Where the receipts move, diamonds, by IPI bin: receipts by IPI bin minus receipts at today's rates, for the stones in each bin; the bars of a panel sum to the state's gap to neutrality.*

![Five panels, one per state. In each, one bar per IPI bin of the battery pack cohort: the bins below the nominal rate lose receipts (blue bars below zero), the bins above it gain them (orange bars above zero), and the two sides cancel, so the gap to neutrality written on each panel is within a fraction of a percent.](../figures/receipts_C27_20_23.svg)

*Where the receipts move, e-bike batteries, by IPI bin: receipts by IPI bin minus receipts at today's rates, for the packs in each bin; the bars of a panel sum to the state's gap to neutrality.*

### When the market moves

The thresholds are solved at today's market, and the Protocol is meant to change it. Two responses are measured at the committed thresholds:

- **Consumers switch.** Units move from the products in the malus bins to those in the bonus bins. Impacts do not change, so neither does the cohort mean (the mean of the products, not weighted by sales). Receipts fall:

| Units moved to the bonus bins | France, T-shirts | All 15 pairs |
| :------------------------------ | :----------------- | :---------------- |
| none (today) | -0.1 % | -0.8 to +0.7 % |
| 10 % | -5.5 % | -3.9 to -5.5 % |
| 25 % | -13.2 % | -9.6 to -13.2 % |

- **Producers improve.** The 3 best-selling T-shirts above 100 cut their impact by 40 %. The cohort is scored again, its mean falls, and every score moves against it: the Linear-Global shirt drops from 138.76 to 116.12, and the Circular-Local shirt, which did nothing, rises from 72.36 to 73.19. The IPI rewards beating the product category, not reaching a fixed line. Receipts stay at +0.3 %, without touching the thresholds.

A bonus-malus that works collects less as consumers respond, until its thresholds are solved again. A state should therefore republish its thresholds on a fixed cycle, as it republishes the cohort means, and may solve them for a margin above neutrality rather than for exact neutrality.

## The break-even premium

Take two products of the same kind, on rates $r_{good}$ and $r_{bad}$. The cleaner one is cheaper at the till as long as its price before VAT is below the other's times $(1 + r_{bad}) / (1 + r_{good})$. The break-even premium, the highest pre-VAT cost premium the cleaner product can carry and still sell for less, is therefore

$$p^* = \frac{1 + r_{bad}}{1 + r_{good}} - 1$$

The same figure reads the other way at an equal shelf price: two products that sell for the same price, VAT included, leave the cleaner producer $p^*$ more per unit before VAT than its competitor, 22.7 % for the French T-shirts. A producer can take the edge as a lower price, as a larger margin, or as any mix of the two.

It depends on the two rates only. No price enters it, and neither does the IPI score: the score decides on which rung each product stands, and the ladder decides what the step between two rungs is worth. The ladder is therefore what sets the strength of the rule, and each state sets its own. The tables below give $p^*$ for every pair of rungs on each state's ladder in this paper: read the row of the cleaner product's rate and the column of the other's. A dash marks a pair with no step up from the row's rate.

France:

| Cleaner product's rate | against 5.5 % | against 10 % | against 20 % | against 25 % | against 35 % |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2.1 % | 3.3 % | 7.7 % | 17.5 % | 22.4 % | 32.2 % |
| 5.5 % | – | 4.3 % | 13.7 % | 18.5 % | 28.0 % |
| 10 % | – | – | 9.1 % | 13.6 % | 22.7 % |
| 20 % | – | – | – | 4.2 % | 12.5 % |
| 25 % | – | – | – | – | 8.0 % |

Switzerland:

| Cleaner product's rate | against 3.8 % | against 8.1 % | against 12 % | against 20 % |
| :----------------------- | :-------------- | :-------------- | :------------- | :------------- |
| 2.6 % | 1.2 % | 5.4 % | 9.2 % | 17.0 % |
| 3.8 % | – | 4.1 % | 7.9 % | 15.6 % |
| 8.1 % | – | – | 3.6 % | 11.0 % |
| 12 % | – | – | – | 7.1 % |

Fictive state A:

| Cleaner product's rate | against 5 % | against 10 % | against 18 % | against 25 % |
| :----------------------- | :------------ | :------------- | :------------- | :------------- |
| 0 % | 5.0 % | 10.0 % | 18.0 % | 25.0 % |
| 5 % | – | 4.8 % | 12.4 % | 19.0 % |
| 10 % | – | – | 7.3 % | 13.6 % |
| 18 % | – | – | – | 5.9 % |

Fictive state B:

| Cleaner product's rate | against 2 % | against 7 % | against 15 % | against 22 % | against 35 % | against 50 % |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0 % | 2.0 % | 7.0 % | 15.0 % | 22.0 % | 35.0 % | 50.0 % |
| 2 % | – | 4.9 % | 12.7 % | 19.6 % | 32.4 % | 47.1 % |
| 7 % | – | – | 7.5 % | 14.0 % | 26.2 % | 40.2 % |
| 15 % | – | – | – | 6.1 % | 17.4 % | 30.4 % |
| 22 % | – | – | – | – | 10.7 % | 23.0 % |
| 35 % | – | – | – | – | – | 11.1 % |

Fictive state C, on its rungs below the open top ([The open top rung](#the-open-top-rung)):

| Cleaner product's rate | against 5 % | against 10 % | against 18 % | against 25 % |
| :----------------------- | :------------ | :------------- | :------------- | :------------- |
| 0 % | 5.0 % | 10.0 % | 18.0 % | 25.0 % |
| 5 % | – | 4.8 % | 12.4 % | 19.0 % |
| 10 % | – | – | 7.3 % | 13.6 % |
| 18 % | – | – | – | 5.9 % |

## The open top rung

A ladder with a single top rate treats every product in its top bin alike. Under fictive state A's T-shirt bins, a product at five times its cohort's mean and one at twenty times both pay 25 %, so the worst products gain nothing by improving from twenty times to five. The score is not the cause: it keeps every product's rank, and the impact multiple $r$, a product's impact divided by its cohort mean, is recovered exactly as $r$ = $S_{ipi}$ / (200 - $S_{ipi}$). What flattens the top is the ladder.

An open top rung keeps the ladder and lets its last rung rise with the impact. The top rate applies at the top bin's lower bound, and every doubling of $r$ above that bound adds a fixed number of VAT points, up to a ceiling the state sets in its state file. Fictive state C is state A with 10 points per doubling and a 95 % ceiling. At the T-shirts' committed thresholds:

| Impact multiple r | 1 | 2 | 3 | 5 | 10 | 20 | 50 |
| :------------------ | :------- | :------- | :------- | :------- | :------- | :------- | :------- |
| IPI | 100.00 | 133.33 | 150.00 | 166.67 | 181.82 | 190.48 | 196.08 |
| State A | 10 % | 18 % | 18 % | 25 % | 25 % | 25 % | 25 % |
| State C | 10 % | 18 % | 18 % | 26.4 % | 36.4 % | 46.4 % | 59.7 % |

The logarithm sits in the rate, not in the score, for three reasons: the score's meaning and its 0 to 200 range do not change; a logarithmic score feeding a ladder with a single top rate would flatten the top just the same; and the state keeps choosing its rates while the thresholds are solved, as for every ladder. The step and the ceiling are the state's political choice.

**What it changes on these cohorts.** The synthetic cohorts have a long tail ([The shape: a rounded nose and a long tail](../annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail)): 15 compliant products reach state A's top bin, which starts at an IPI of 161.6 to 164.2 once solved, and the worst of them score 177.39, 186.33 and 176.77. Under state A they all pay 25 %; under state C the worst compliant T-shirt pays 32.9 %. Solved for neutrality, state C's bonus bins come out at least as wide as state A's on every cohort (T-shirt bounds 59.6 / 99.3 / 129.1 / 163.8 against 59.6 / 99.3 / 129 / 163.8): what the top rung collects pays for more of the cleaner products. In the tail case, the Linear-Global T-shirt made 10 times worse than today scores 192.91 and pays 25 % under state A, 50.9 % under state C; solved again, state C's bonus bins are wider still (bounds 61.1 / 101.8 / 132.3 / 168 against 59.6 / 99.3 / 129.1 / 163.8). Because the 100 is a trimmed mean, the extreme product moves no one else's score: the Circular-Local shirt stays at 72.36 (under a plain mean it would fall from 54.92 to 49.44), and receipts at the old thresholds move by +1.5 % under state A and +6.2 % under state C.

**Where VAT should stop.** Very high rates exist for some goods, such as the registration taxes several countries levy on cars, but they are excise or registration taxes on top of VAT, not VAT. VAT is collected in stages along the supply chain, and very high rates raise the reward for fraud and for buying across a border. The Protocol therefore recommends a ceiling around 100 % for the IPI's VAT rates; a state that wants more should add an excise-style IPI surcharge, outside VAT. A product that should not be sold at all is a matter for the Ecodesign for Sustainable Products Regulation, which lets the Commission set minimum performance requirements that keep the worst products off the market. The IPI prices along the range; it is not the ban.

## The penalty ladder and the non-declaration rate

A state's file holds two ladders. Its VAT ladder maps scores to rates, with one rung above it, the non-declaration rate, for every product that is not a compliant declaration: a study above DQR 3.0, a required impact category left out, or no declaration at all. Its penalty ladder maps the PEF's levels a compliant declaration can reach to factors. To find a compliant product's rung, the state multiplies its impact multiple by the factor of its level and reads its VAT ladder at the score of that adjusted multiple ([How it is calculated](../annex/b-score.md#how-it-is-calculated)).

| State | Excellent | Very good | Good | Highest rate a declarer pays | Not declared |
| :--- | :--- | :--- | :--- | :--- | :--- |
| France | 1 | 1.1 | 1.2 | 35 % | 45 % |
| Switzerland | 1 | 1.1 | 1.2 | 20 % | 33 % |
| Fictive state A | 1 | 1.1 | 1.2 | 25 % | 32 % |
| Fictive state B | 1 | 1.15 | 1.3 | 50 % | 65 % |
| Fictive state C | 1 | 1.1 | 1.2 | 95 % | 100 % |

Excellent data costs nothing in every state, and no level may cost less than a better one (1.0 ≤ very good ≤ good). The non-declaration rate must be above every rate a declarer pays; with an open top rung, it is the ceiling. The code refuses a state file that breaks either rule. The factors and the rates are this paper's projections.

**Declaring always pays.** In the three cohorts, the worst declarer pays the ladder's top rate at most, and a product that is not declared pays more, in every state:

| State | The worst declarer in the three cohorts pays | Not declared |
| :---------------- | :--------------------------------------------- | :------------- |
| France | 35 % | 45 % |
| Switzerland | 20 % | 33 % |
| Fictive state A | 25 % | 32 % |
| Fictive state B | 50 % | 65 % |
| Fictive state C | 40.7 % | 100 % |

**Neutrality and the surplus.** The thresholds are solved on the compliant declarations, so neutrality holds for every producer that takes part ([Revenue neutrality](#revenue-neutrality)). What the 34 products that are not compliant pay comes on top, as a share of today's receipts:

| Cohort | France | Switzerland | Fictive A (5 bins) | Fictive B (7 bins) | Fictive C (open top) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| T-shirts (C14.14.30) | +10.8 % | +26.6 % | +19.0 % | +16.9 % | +77.7 % |
| Diamonds (C32.12.11) | +10.1 % | +24.9 % | +17.8 % | +15.8 % | +72.9 % |
| E-bike batteries (C27.20.23) | +14.1 % | +34.8 % | +24.9 % | +22.1 % | +101.8 % |

The surplus is set by two assumptions of this paper: that about one product in nine does not declare, and the rates above. With an open top rung, fictive state C charges its ceiling, 100 %, which doubles the receipts of a cohort where few declare. The surplus falls to nothing as producers declare, so a state should not plan on it; during an introductory period it does not arise at all.

**What it does not close.** A compliant study may use default datasets for the inputs a company buys, up to the PEF's limit. A producer buying from dirtier suppliers than average can then declare near the mean and be priced at the factor for its level. The PEF closes the route for the processes a company runs itself, where it requires company-specific data (Annex I, 4.6.5.4, situation 1); for purchased inputs it stays open, until passports carry the share of a product's impact that rests on default datasets.

## Equity

Whether the IPI makes VAT more or less regressive depends on what households buy. Where local and simpler products have lower impacts, lower-income households may pay less VAT on them; where cleaner products sit mostly in richer households' budgets, the reduced rates go there. Neither has been measured: the effective VAT rate by household basket is an open question ([Open questions](../annex/i-limitations.md#open-questions)). The whitepaper recommends keeping staples inside the IPI, with no exceptions ([Objections and limits](../whitepaper.md#objections-and-limits)).

## Checking the declarations

The proposal is to link the [Digital Product Passport (DPP)](https://data.europa.eu/en/news-events/news/eus-digital-product-passport-advancing-transparency-and-sustainability) to the national tax portal, so that tax authorities could verify a product's score at the point of sale, catch scores misdeclared to win a lower VAT rate, and let small firms file their returns automatically through [EBSI](https://ebsi.eu). Today the battery passport, the first in force, carries a carbon footprint declaration and no PEF profile. Who checks the declarations behind the scores, at what cost and at what scale, is not yet answered ([Open questions](../annex/i-limitations.md#open-questions)).

The commands that produce this annex's tables and charts are in [Reproduce the figures](../annex/k-reproduce.md#reproduce-the-figures).
