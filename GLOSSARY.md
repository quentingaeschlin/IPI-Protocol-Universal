<!-- Generated from GLOSSARY.qmd by `quarto render`: edit the .qmd, not this file. -->

# Glossary

**Version:** 3.0.0

Each term has one meaning in the whitepaper and its annexes; the words marked *not used* are not used for it.

## The score

- **IPI (Induced Pollution Index).** A product's score from 0 to 200 against the cohort mean of its product category. 100 is the cohort mean; a lower score is a cleaner product. *Not used:* rating, label.
- **Product category.** The products that serve the same function, keyed by a CPA code, and scored against each other. *Not used:* category, on its own.
- **Impact category.** One of the 16 environmental effects the PEF method measures, such as climate change or water use. *Not used:* category, on its own.
- **Cohort.** All the products of one product category that are scored together at one publication. *Not used:* peer group, panel.
- **Cohort mean.** The trimmed mean of the impacts of a cohort's compliant declarations. It scores 100 by definition, and it moves as the cohort moves: every product that improves raises the bar for the others. *Not used:* representative product, base 100, benchmark, anchor.
- **Trimmed mean.** The mean of a cohort without its dirtiest 20 %. A trimmed product is still scored and taxed in full.
- **Representative product.** The EU's modelled product for a PEFCR category. Reference data only; the term is never used for the cohort mean.
- **Synthetic cohort.** Products generated around a centre, a mock-up used until a product category has a declared cohort.
- **Functional unit.** What a product's impacts are counted per: one use of a T-shirt, one kWh delivered by a battery, one carat of a stone. *Not used:* per item.
- **Data quality rating (DQR).** The PEF method's grade of a study's data, from 1 (best) to 5, read in five levels: excellent, very good, good, fair, poor. Each product carries its study's DQR beside its score.
- **Penalty ladder.** A state's factors for the PEF's data quality levels a compliant declaration can reach: what it charges on a product's impact before reading its VAT ladder. Excellent data costs nothing in every state.
- **Non-declaration rate.** The rate a state charges, above every rung of its VAT ladder, on a product that is not a compliant declaration: a study above DQR 3.0, a required impact category left out, or no declaration. *Not used:* data-quality penalty inside the score, default penalty, gap fill, worst-in-class penalty.
- **Primary, secondary, default data.** Measured by the producer; industry-average datasets; generic values.

Worst-in-class is not a term of the Protocol. It may be discussed only as a rate a state could apply to one segment of a cohort.

## The VAT side

- **VAT ladder.** A state's ordered set of VAT rates.
- **Rung.** One rate on a state's ladder. *Not used:* tier, level.
- **VAT rate.** The rate a rung charges. *Not used:* VAT value, VAT level.
- **Nominal rate.** The rate a product's kind of good pays today.
- **IPI bin.** A range of scores mapped to one rung. *Not used:* VAT bin.
- **Threshold.** The score where one IPI bin ends and the next begins. A state sets and reviews its thresholds on its own.
- **Open top rung.** A top rung whose rate rises with each doubling of a product's impact (fictive state C only). *Not used:* open top tier.
- **Today's rates, rates by IPI bin.** Today's law, where each VAT rate is tied to a kind of good, and the proposal, where it is tied to the IPI bin. The fiscal annex abbreviates them CMO (current mode of operation) and FMO (future mode of operation); the whitepaper does not. *Not used:* CMO and FMO in the whitepaper; "phase one".
- **Revenue neutrality.** Receipts with rates by IPI bin equal receipts at today's rates, on the same cohort and the same sales. It needs rungs above the nominal rate.

## The instruments

- **PEF.** Product Environmental Footprint: the EU's life-cycle method for measuring a product's impacts across the impact categories.
- **EF 3.1.** The EU's reference package of characterisation, normalisation and weighting factors the IPI uses.
- **PEFCR.** Product Environmental Footprint Category Rules: for one product category, its scope, functional unit, required impact categories and representative product.
- **CPA code.** The EU's classification of products, which keys a product category; it maps to the UN's Central Product Classification (CPC).
- **DPP.** Digital Product Passport: the EU's digital record of one product, created by the ESPR, which would carry a product's declared impacts and its score.
- **ESPR.** Ecodesign for Sustainable Products Regulation, Regulation (EU) 2024/1781.
- **EBSI.** European Blockchain Services Infrastructure: a blockchain infrastructure for public services, run by a consortium of EU Member States, proposed here to record certified scores; not implemented.

*Smart VAT* is not used for the proposal.

## Notation

Every symbol the whitepaper and its annexes use, with its unit and the section that defines it. A subscript makes a different symbol: $r$ alone is the impact multiple, while $r_{good}$ and $r_{bad}$ are VAT rates; $S_{ipi}$ is the score, while $S_i$ counts units sold; $p$ is a price, while $p^*$ is a premium. The index $i$ runs over impact categories in the score, and over products elsewhere.

| Symbol | Meaning | Unit | Defined in |
| :--- | :--- | :--- | :--- |
| $I$ | A product's impact per functional unit: its impacts normalised, weighted and summed | Dimensionless, per functional unit | [The formula](annex/b-score.md#the-formula) |
| $E_i$ | The product's declared impact in impact category $i$ | The impact category's own unit, such as kg CO₂ eq | [The formula](annex/b-score.md#the-formula) |
| $N_i$ | The EF 3.1 normalisation factor of impact category $i$ | The same unit as $E_i$ | [The formula](annex/b-score.md#the-formula) |
| $W_i$ | The EF 3.1 weighting factor of impact category $i$ | Dimensionless | [The formula](annex/b-score.md#the-formula) |
| $FU$ | The functional unit: the service the product delivers | The product category's unit: wears, kWh, carats | [The formula](annex/b-score.md#the-formula) |
| $\bar{I}_{cat}$ | The cohort mean: the trimmed mean of the impacts of a product category | As $I$ | [The cohort mean and its trim](annex/b-score.md#the-cohort-mean-and-its-trim) |
| $r$ | The impact multiple: a product's impact divided by its cohort mean | Dimensionless | [The formula](annex/b-score.md#the-formula) |
| $S_{ipi}$ | The IPI, a product's score | Dimensionless, on the IPI's scale | [The formula](annex/b-score.md#the-formula) |
| $m$ | The multiplier of a synthetic product on its cohort's centre | Dimensionless | [The shape: a rounded nose and a long tail](annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail) |
| $f$ | The floor of $m$ | Dimensionless | [The shape: a rounded nose and a long tail](annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail) |
| $\mu$ | The location of the log-normal draw, which places the median of $m$ | Dimensionless | [The shape: a rounded nose and a long tail](annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail) |
| $\sigma$ | The spread of the log-normal draw, which sets the length of the tail | Dimensionless | [The shape: a rounded nose and a long tail](annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail) |
| $Z$ | A draw from the standard normal distribution | Dimensionless | [The shape: a rounded nose and a long tail](annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail) |
| $\Phi$ | The cumulative distribution function of the standard normal distribution | Dimensionless | [The shape: a rounded nose and a long tail](annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail) |
| $k$ | A multiple of the centre, in the share of synthetic products above it; and the factor a state's design thresholds are multiplied by when they are solved | Dimensionless | [The shape: a rounded nose and a long tail](annex/c-cohorts.md#the-shape-a-rounded-nose-and-a-long-tail), [Solving the thresholds](annex/d-vat.md#solving-the-thresholds) |
| $p$ | A synthetic product's price before VAT | Currency | [Price](annex/c-cohorts.md#price) |
| $\bar{p}$ | The mean price of the cohort's centre | Currency | [Price](annex/c-cohorts.md#price) |
| $s_p$ | The standard deviation of the centre's price | Currency | [Price](annex/c-cohorts.md#price) |
| $\beta$ | The strength of the relation between impact and price | Dimensionless | [Price](annex/c-cohorts.md#price) |
| $x_{(i)}$ | The impact of the eligible product ranked $i$, from the lowest | As $I$ | [A trimmed mean](annex/c-cohorts.md#a-trimmed-mean) |
| $n$ | The number of eligible products in a cohort | Count | [A trimmed mean](annex/c-cohorts.md#a-trimmed-mean) |
| $t$ | The number of products trimmed from the mean | Count | [A trimmed mean](annex/c-cohorts.md#a-trimmed-mean) |
| $s$ | The trimmed share | Share | [A trimmed mean](annex/c-cohorts.md#a-trimmed-mean) |
| $S_i$ | The units sold of product $i$ | Units | [Revenue neutrality](annex/d-vat.md#revenue-neutrality) |
| $P_i$ | The price before VAT of product $i$ | Currency | [Revenue neutrality](annex/d-vat.md#revenue-neutrality) |
| $r_{good}$ | The VAT rate of the cleaner of two products | Rate, in percent | [The break-even premium](annex/d-vat.md#the-break-even-premium) |
| $r_{bad}$ | The VAT rate of the other product | Rate, in percent | [The break-even premium](annex/d-vat.md#the-break-even-premium) |
| $p^*$ | The break-even premium: the highest cost premium before VAT the cleaner product can carry and still sell for less | Share of the price before VAT | [The break-even premium](annex/d-vat.md#the-break-even-premium) |
