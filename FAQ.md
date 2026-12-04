# Frequently asked questions

**Version:** 3.0.0

> **Notice.** The VAT rates used here are for illustration purposes only. The rates above today's nominal rates are projections, and the sales volumes are for the simulation only.

The whitepaper answers these questions at length, in [Objections and limits](whitepaper.md#objections-and-limits). The answers below are the short form.

## 1. Does the IPI take a state's VAT out of its hands?

No. The IPI is a measuring rod, not a tax rate. It gives each product a score against the other products of its kind. The state keeps everything else: its VAT ladder, its IPI bins and the thresholds between them. The score only decides on which rung a product stands; the ladder decides what the step between two rungs is worth.

The shopper never needs to read a score. The IPI moves the shelf price towards the cleaner product. In the T-shirt case, a clean shirt and a polluting one at the same pre-VAT price, €18.04, sell today at €21.65 each and under the IPI at €19.84 and €24.35, so the cleaner one is €4.51 cheaper. The two diamonds, at the same price too, sell at €5,878.92 against €6,965.55.

When the cleaner product costs more to make, it stays the cheaper one at the till while its pre-VAT price is less than 1.23 times the other's, under France's 10 % and 35 %. That figure depends on the two VAT rates alone, not on the price or the score ([The break-even premium](annex/d-vat.md#the-break-even-premium)).

## 2. Does it raise prices?

Not on the whole. The IPI is a bonus-malus that a state solves for revenue neutrality: what the dirtiest products pay extra is what the cleanest pay less, at today's market ([Annex D](annex/d-vat.md#revenue-neutrality)).

- **Today's rates:** every product of a kind pays one nominal rate. In France all T-shirts pay 20 %.
- **Rates by IPI bin:** the state maps IPI bins to its VAT ladder: its existing rates below the nominal for the cleanest products, the nominal in the middle, and one or two new rates above it for the dirtiest.

Neutrality needs those rates above the nominal. Applied to a state's existing rates alone, the IPI would give every product below the nominal a cut while nothing paid more, and receipts could only fall. The rates above the nominal are projected here for France (25 and 35 %) and Switzerland (12 and 20 %). The repository benchmarks five states, one of them with an open top rung, and prints the receipts before and after (`python main.py`); the gaps are within 0.8 %.

Neutrality holds at a given market, and the Protocol exists to move it. When producers improve, the cohort mean moves with them and receipts stay close to neutral. When consumers switch to the cleaner products, receipts fall: by 3.9 to 5.5 % across the 15 benchmarked pairs when a tenth of the units in the malus bins move to the bonus bins (`python tools/sensitivity.py`). A state therefore republishes its thresholds on a fixed cycle, and may solve them for a small margin above neutrality.

The whitepaper recommends keeping staples inside the IPI, with no exceptions: within each product category, the products with the lowest footprint get the lowest rates. Whether the IPI makes VAT more or less regressive depends on what households buy, and it has not been measured ([Equity](annex/d-vat.md#equity)).

## 3. What does it ask of a small producer?

A declaration. A verified footprint costs money, and a small producer bears that cost on fewer units. No producer is obliged to buy one: a producer can declare nothing and still sell, at the non-declaration rate. The cost of declaring is therefore the entry price to every lower rung, and it must stay within reach of the smallest producers.

The Protocol asks for a simplified route for them, a self-declaration as simple and as cheap as the one a simple product needs for its CE marking. It also proposes that a producer inherit the verified scores of its suppliers through the [Digital Product Passport (DPP)](https://data.europa.eu/en/news-events/news/eus-digital-product-passport-advancing-transparency-and-sustainability) and [EBSI](https://ebsi.eu). Both are proposals: neither this repository nor the passport does it today. The passport registry is live, and the first passport, for batteries, applies from 18 February 2027.

What a verified IPI would cost a producer is not yet known; it is an open question in [Annex I](annex/i-limitations.md).

## 4. What stops a producer from declaring a better footprint than it has?

Two things in the design, and verification behind them.

The IPI rests on the EU's Product Environmental Footprint (PEF) method, with the EF 3.1 reference package. Every PEF study carries a data quality rating, and each state prices it on its own penalty ladder: in this repository's France, data of good quality costs 20 % on the impact, while excellent data costs nothing.

Declaring always pays. A product whose study is above DQR 3.0, that leaves a required impact category out or that declares nothing pays the non-declaration rate, 45 % in France, above the 35 % the worst declarer pays.

A false declaration is a different matter, and the answer to it is verification and sanctions, as for any tax declaration. Who verifies, at what scale and at what cost is not settled ([Annex I](annex/i-limitations.md#open-questions)).

## 5. Why is the Protocol open source?

An instrument that sets tax rates must be open to checking.

- **The method.** Anyone can read how a score is computed, audit the weights and run the test suite.
- **The figures.** Every figure the texts quote is computed by the code from the data files. A state's thresholds are data; anyone can rerun its receipts on them.
- **The use.** Any jurisdiction, retailer or software maker can build on the same rule without asking.

## 6. Is the IPI compatible with WTO rules?

It has not been tested, and only a dispute would settle it.

The IPI applies the same criteria to domestic and imported goods, based on measured performance, which is what GATT Article III:2 asks of an internal tax on like products. Taxes that vary with a measured property of a product already exist and are applied to imports in the same way, such as Vaud's vehicle tax by CO2 per kilometre, with a surcharge when the emissions are not known, and France's malus.

The hard case is products that differ only in how they were made: whether they are like is not settled, and if they are, a state can rely on the general exceptions of Article XX, which WTO case law has opened to measures based on how products are made. Those cases ask for the same rules whatever the origin, and for every producer, abroad as at home, to be able to declare and have its own figures verified ([Trade law](annex/i-limitations.md#trade-law)).

The IPI is also not a border measure like the EU's [Carbon Border Adjustment Mechanism (CBAM)](https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism_en), which charges importers of certain goods for their embedded carbon. The IPI is an internal VAT rate, the same for an imported and a domestic product at the same score.
