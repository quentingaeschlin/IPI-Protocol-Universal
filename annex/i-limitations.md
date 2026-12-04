<!-- Generated from i-limitations.qmd by `quarto render`: edit the .qmd, not this file. -->

# Limitations and open questions

This annex gathers what the IPI cannot do yet and what the Protocol has not decided, each with where the code stands today. It supports [Objections and limits](../whitepaper.md#objections-and-limits) and [What is demonstrated, and what is not](../whitepaper.md#what-is-demonstrated-and-what-is-not), which state the main limits; the detail is here.

## Limitations of the method and the data

- **The cohorts are mock-ups.** No product category has a declared cohort. Every score in this paper is a ratio to a synthetic cohort of 102: two hand-written products and 100 generated around a centre, with a floor and a long tail whose parameters are assumptions ([The shape: a rounded nose and a long tail](../annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail)). Every score illustrates the method; none is a finding about a real product. The two T-shirts are the EU's representative product scaled by 0.5 and 2.
- **The cohort decides the score.** The same product scores 72.12, 72.36 or 79.71 depending on who else is in its cohort ([The formula](../annex/b-score.md#the-formula)). 23 clean entrants move it across a French bin, from 10 % to 20 %: by design, the race moves the 100.
- **The score moves with the cohort.** A product's IPI changes when its competitors change, even if it does not. That is the incentive, and also a year-to-year volatility a taxpayer will notice.
- **A single top rate flattens the top.** The score keeps every product's rank, and each score carries its impact multiple, $r$ = $S_{ipi}$ / (200 - $S_{ipi}$); but a ladder whose top bin pays one rate treats a product at twice the mean like one at twenty times. The open top rung ([The open top rung](../annex/d-vat.md#the-open-top-rung)) removes this, and is shown on fictive state C only; France, Switzerland and fictive states A and B keep a single top rate.
- **The long tail is an assumption.** The synthetic cohorts follow a shifted log-normal with a floor of 0.3 and σ = 1, and prices fall mildly as impacts rise. No EU source publishes how impacts are spread, so these figures are this paper's choice, not measured. Real distributions are needed to size the top of a ladder.
- **The trimmed mean bounds what one product weighs, not what a producer can do.** Under a plain mean, one copy of the Linear-Global T-shirt made 10 times dirtier would cost the Circular-Local shirt 5.61 points; under the trimmed mean, one copy costs it 0.00, whether it is that dirty or no dirtier than the original (0.00). But plain copies of the Linear-Global shirt move the Circular-Local shirt by a point after 3 under the trimmed mean, against 5 under a plain mean: the trimmed mean sits lower, and each product added at the top lets one it used to trim back into the mean. Flooding a product category stays possible under the unweighted mean. The Protocol proposes a mean weighted by sales against it ([Objections and limits](../whitepaper.md#objections-and-limits)): a variant that does not sell then weighs nothing. The code keeps the unweighted trimmed mean, because its sales are mock-ups. Weighting has a second effect the simulation does not show: when shoppers move to cleaner products, a weighted mean falls with them, every score rises a little, and part of the receipts lost come back before the thresholds are reviewed.
- **Data coverage follows the EU's figures.** The batteries are scored on 12 of the 16 impact categories their PEFCR requires, because its benchmark does not report the other four in EF 3.1 units ([The two packs](../annex/f-battery.md#the-two-packs)). Diamonds have no PEFCR; the six impact categories used are the case's own choice ([The diamond case](../annex/g-mining.md#the-diamond-case)).
- **Not declaring is priced by a rule of the Protocol, where the PEF stops.** A product whose study is above DQR 3.0, that leaves a required impact category out or that declares nothing pays the state's non-declaration rate ([The penalty ladder and the non-declaration rate](../annex/d-vat.md#the-penalty-ladder-and-the-non-declaration-rate)). A compliant study may still use default datasets for the inputs a company buys, up to the PEF's own limit: a producer buying from dirtier suppliers than average can then land near the middle of its cohort. Closing that route needs the share of a product's impact that rests on default datasets, which no passport carries yet. The non-declaration rates, the penalty factors and the share of products that do not declare are this paper's assumptions.
- **Few PEFCRs.** The cases use one approved PEFCR (apparel and footwear), one lapsed one (batteries) and none for diamonds.
- **The single score is not for shoppers under the PEF rules.** The Apparel and Footwear PEFCR v3.1 bars the PEF single score from business-to-consumer communication. The IPI is a fiscal score, read by tax systems ([Objections and limits](../whitepaper.md#objections-and-limits)).
- **EF 3.1 inventory data.** The EF 3.1 datasets stopped being available for new studies at the end of 2025. The method's factors remain the Commission's current package, and a successor is expected.

## Limitations of the fiscal model

- **Neutrality holds at a given market.** The thresholds are solved at today's mock-up sales mix. When shoppers switch to cleaner products, receipts fall: by 3.9 to 5.5 % when a tenth of the malus units move, 9.6 to 13.2 % at a quarter ([When the market moves](../annex/d-vat.md#when-the-market-moves)). Thresholds must be solved again on a cycle.
- **The cleaner product is not always the cheapest.** At equal prices before VAT it wins at the till ([Three products, one rule](../whitepaper.md#three-products-one-rule)). Where it costs more to make, it wins only while its premium stays below the break-even the two rates set (22.7 % between France's 10 % and 35 %, [The break-even premium](../annex/d-vat.md#the-break-even-premium)); above it, the IPI narrows the gap without closing it.
- **Sales volumes are mock-ups.** No EU source publishes sales per product. The volumes are drawn for the simulation, independently of the IPI.
- **The rates above the nominal do not exist.** France's 25 / 35 %, Switzerland's 12 / 20 % and the fictive ladders are projections. In the EU they need the VAT Directive changed ([What exists today, and what is the proposal](../annex/d-vat.md#what-exists-today-and-what-is-the-proposal)).
- **The bins are a state's instrument, for good and ill.** Infinitely many sets of thresholds balance a budget, which lets a state raise its take without changing a headline rate. The only safeguard the code offers is that thresholds are published data that anyone can compute the receipts from.

## Trade law

Whether the IPI meets the rules of the World Trade Organization has not been tested, and only a dispute would settle it. What can be said is what is settled, what is arguable, and what no case has yet covered. The sources are in [Trade law](../annex/j-sources.md#trade-law).

**Settled.**

- An internal tax must not charge imported products more than like domestic products (GATT, Article III:2).
- A state may draw distinctions between products that are like, as long as the imported products as a group are not treated less favourably for that reason (EC – Asbestos, para. 100).
- Taxes keyed on a measured property of a product, the same for domestic and imported goods, are common. Vaud's annual vehicle tax rises and falls with a car's weight, power and CO2 emissions per kilometre, with a surcharge when the emissions are not known. France's malus charges cars by their CO2 emissions at their first registration in France, on a scale for cars first registered abroad as well as at home. The IPI generalises that shape to every product category with a PEFCR, and Vaud's surcharge on unknown emissions is the precedent for its non-declaration rate.

**Arguable.**

- **Likeness.** WTO case law decides likeness by the competitive relationship between products, and has accepted that evidence of a product's health risks bears on it, through its physical properties and consumers' tastes (EC – Asbestos, paras. 99, 113 and 122). Whether an environmental footprint can do the same, so that a clean and a dirty version of a product are not like, is open. A legal opinion written for Switzerland's environment office on a carbon border adjustment finds that newer approaches could hold low-carbon and carbon-intensive products unlike, with "a fair degree of uncertainty".
- **How a product is made.** Measures that depend on how products are made are not, for that reason alone, beyond justification under the general exceptions of Article XX (US – Shrimp). The same opinion gives a carbon border adjustment a good chance under paragraph (g), the conservation of exhaustible natural resources, or paragraph (b), the protection of life and health, provided it meets the chapeau of Article XX: no arbitrary or unjustifiable discrimination.
- **Origin-neutral is not enough by itself.** A distinction by production method that harms imported products in fact must be even-handed, and the harm must come only from a legitimate regulatory distinction (US – Tuna II).

**Untested.**

- No case has tested a consumption tax on every product of a product category keyed on a life-cycle score.
- **Defaults.** The Swiss opinion accepts default values for importers only where an importer can show that it does better than the default, and warns that defaults set at the worst producers may be found punitive. The IPI's non-declaration rate and its fill at the cohort's worst declared value apply in the same way to domestic products, and any producer escapes them by declaring. Whether that is enough turns on whether declaring and verification are as accessible to a producer abroad as to one at home.

**Design rules that follow.** The cases above, read together, ask six things of a state adopting the IPI:

1. The same rules for every product, whatever its origin.
2. Every producer may declare its own figures and is scored on them, never on a default it cannot rebut.
3. Declaring and verification open to producers abroad on equal terms: verifiers accredited abroad, mutual recognition of verifications, and the simplified route for small producers ([Proposals beyond the code](../annex/b-score.md#proposals-beyond-the-code)).
4. Published thresholds, ladders and criteria.
5. An environmental objective documented from the start, for a defence under Article XX.
6. An introductory period, and cooperation with trading partners, before the non-declaration rate applies.

**The weight of Article XX.** The general exceptions are the heavier route. The state must show that the measure falls under a paragraph, that it is necessary or related to its aim, and that it meets the chapeau; the chapeau's test of even-handed application is where such defences have most often failed. The design rules above are what that test asks for. The paper's position is that a tax treating every origin alike should not need that defence at all: should trade rules be read to shield the most damaging production from it, the rules would need to change, and international climate negotiations are where that case would be made.

## Open questions

Some questions belong to the concept: any jurisdiction that adopts it meets them. Others are each jurisdiction's to answer, with its own institutions; the paper names them and does not settle them.

### Questions of the concept

- **Distribution.** The effective VAT rate by household basket, which says whether the IPI makes VAT more or less regressive ([Equity](../annex/d-vat.md#equity)). The simulator could produce that table, and does not yet. Two arguments bear on it. Part of the premium cleaner products carry today is market positioning, not production cost, so a basket on today's shelf prices would overstate what they cost households; and production costs per product are not public, so a basket on costs cannot be built.
- **Trade law.** Whether a VAT rate that differs by how a product is made, on like products, meets GATT Article III:2, or else Article XX ([Trade law](#trade-law)). Only a dispute would settle it.
- **Gaming.** Two routes that any score setting a tax rate invites: moving the cohort mean, by flooding a product category with variants, which the trim limits for one extreme product but not for many, and a mean weighted by sales would answer ([Limitations of the method and the data](#limitations-of-the-method-and-the-data)); and misdeclaring a footprint, which only verification and sanctions answer.

### Questions each jurisdiction answers

- **The cohort.** Who must join a product category's cohort (every product sold with a passport, or volunteers), its minimum size before a score is used for tax, how often the mean is republished, how a new entrant is scored before the next publication, and how a taxpayer learns the mean behind the score on their receipt.
- **The trim.** The 100 is a mean trimmed at the top, so that extreme products cannot move every other product's score while a clean newcomer still pulls the 100 down at once. The share trimmed, 20 %, and the minimum cohort, 20, are this paper's choices; what a cohort used for tax needs is open.
- **Governance.** Who owns the table of product categories, who approves a new one, who runs the cohorts, who accredits verifiers, and who arbitrates a disputed score. A tax instrument needs a named operator; the Protocol does not yet say whose.
- **Cost.** What a verified IPI costs a producer, a verifier and a state. A full PEF study with primary data is a substantial expense; whether the IPI is usable by small producers, such as those the cases describe, turns on this figure.
- **Administrative capacity.** Who checks the declarations behind the scores, at what scale, and how misdeclaration is detected and sanctioned. The checks at the point of sale described in [Checking the declarations](../annex/d-vat.md#checking-the-declarations) are a proposal.
- **Related instruments.** The IPI should be compared with what already exists: the reduced VAT rates the Directive's Annex III already allows on some environmental grounds; the eco-modulation of extended producer responsibility fees, which already prices products by environmental criteria; carbon taxes such as France's contribution climat-énergie; the EU's emissions trading systems, including ETS2; and CBAM at the border. What the Protocol adds is the combination, a revenue-neutral score relative to the cohort mapped onto a state's own VAT ladder. It cannot claim the parts.
