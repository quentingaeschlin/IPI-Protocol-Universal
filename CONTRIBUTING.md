# Contributing to the IPI Protocol

The IPI is a concept, set out in the [whitepaper](whitepaper.md) and demonstrated on mock-ups by the code in this repository. Much of what would make it usable is still open, and the open questions are listed in [Annex I](annex/i-limitations.md#open-questions). Contributions that close one of them, or show that an answer given here is wrong, are the most useful.

## Where help is needed

- **Life-cycle assessment.** The score follows the EU's PEF method. Review how it is applied, the impact categories chosen where no PEFCR exists, and how data quality is recorded and priced. Add a product category, with its PEFCR status and its sources.
- **Public finance.** The simulator solves thresholds for revenue neutrality on synthetic cohorts. The effective VAT rate by household basket, which would say whether the IPI makes VAT more or less regressive, is not computed yet.
- **Tax and trade law.** What a jurisdiction would have to change to apply a VAT rate by score, and how the IPI stands under WTO rules, are argued in the texts and tested nowhere.
- **Data infrastructure.** Carrying a declaration and its score from producer to tax authority to till is a proposal here. Schemas for the Digital Product Passport, a registry of certified scores and the link to till systems are not built.
- **Other jurisdictions.** The texts use the EU's instruments as the worked example. A state file for a real VAT, GST or sales tax ladder, with its sources, extends the benchmark.

## How to propose a change

1. **Open an issue first** for anything that changes the method, a parameter or a figure, in the [Issues tab](https://github.com/quentingaeschlin/IPI-Protocol-Universal/issues). For a larger proposal, open a thread in [GitHub Discussions](https://github.com/quentingaeschlin/IPI-Protocol-Universal/discussions/landing).
2. **Fork the repository and work on a branch.**
3. **Run the checks** before you submit: `python -m pytest -q`, and `python3 tools/dossier.py` after any change to the code, the data or a `.qmd` file. The [README](README.md#run) says what each needs.
4. **Open a pull request.** Describe the problem it solves, cite your scientific or legal sources (for instance [JRC EF 3.1](https://eplca.jrc.ec.europa.eu)), and include the statement: *"I agree to license my contribution under the project's licences: [MIT](LICENSE) for code and data, [CC BY 4.0](LICENSE-TEXTS.md) for texts."*

## The rules the repository keeps

- **Every figure is computed.** A figure the texts quote comes from the code and the data files, never from a keyboard. Outside facts are typed and cited. The tests refuse a typed figure.
- **Edit the source, not the output.** The whitepaper, the glossary and the annexes are written as `.qmd`. Their `.md` files, the tables in `_generated/` and the charts in `figures/` are written by the one command.
- **One word, one meaning.** The [glossary](GLOSSARY.md) fixes the terms and the symbols, and lists the words not used. The tests check the texts against it.
- **Use what exists, mark what does not.** The Protocol uses what the EU has defined (PEF, the PEFCRs and their CPA codes, the DPP, EBSI) as closely as it is defined, and says plainly when something is a mock-up of a thing that does not exist yet: a fictive state, a product category without a PEFCR, a rate applied by score. `pefcr_status` in the product category table and `mockup` in each data file's provenance are that rule in data.
- **The method follows the science.** A change to the method rests on peer-reviewed life-cycle assessment or on the EU's own PEF guidance.
- **The state decides.** The IPI is the measuring rod. The ladder, the bins, the thresholds and the penalty factors are each state's to set, and the texts present every parameter as a recommendation.
- **No slogans, no emoticons.** The texts are written for tax-policy officials and policy researchers. They say what is demonstrated, what is a mock-up and what is a proposal, and claim nothing more.
