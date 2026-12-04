<!-- Generated from h-infrastructure.qmd by `quarto render`: edit the .qmd, not this file. -->

# Data infrastructure

This annex details how a product's score would travel in its [Digital Product Passport (DPP)](http://data.europa.eu/eli/reg/2024/1781/oj), the passport created by the Ecodesign for Sustainable Products Regulation, and the ledger the Protocol proposes for it, the [European Blockchain Services Infrastructure (EBSI)](https://ebsi.eu). It supports [What must exist for it to work](../whitepaper.md#what-must-exist-for-it-to-work). None of it is implemented: the Protocol's code scores products from declared figures.

## What the passport would carry

The Protocol proposes that the passport carry each product's score in a form that customs, retail and tax systems can read, so that the rate a product pays can be looked up at the till. The product's own declaration, the input the score is computed from, is in Annex B ([The input a passport would carry](../annex/b-score.md#the-input-a-passport-would-carry)); the passport would carry the result.

### The score as a verifiable credential

For the score to be checked across systems and borders, the Protocol proposes to issue it as a W3C Verifiable Credential in JSON-LD, signed by an accredited verifier. No passport carries it today, and the Protocol's own context below points to the Protocol's public code as a placeholder, since no context document is published:

``` json
{
  "@context": [
    "https://www.w3.org/2018/credentials/v1",
    "https://github.com/quentingaeschlin/IPI-Protocol-Universal"
  ],
  "type": ["VerifiableCredential", "EnvironmentalImpactCredential"],
  "issuer": "did:ebsi:certifier-id-12345",
  "issuanceDate": "2026-03-01T10:00:00Z",
  "credentialSubject": {
    "id": "urn:dpp:eu:product-serial-98765",
    "cpa_code": "C14.14.30",
    "ipi_score": 84.2,
    "ipi_cohort_size": 1240,
    "ipi_version": "3.0.0"
  },
  "proof": {
    "type": "EcdsaSecp256k1Signature2019",
    "created": "2026-03-01T10:00:00Z",
    "verificationMethod": "did:ebsi:certifier-id-12345#keys-1",
    "proofPurpose": "assertionMethod",
    "jws": "eyJhbGciOiJFUzI1NksiLCJiNjQiOmZhbHNlLCJjcml0IjpbImI2NCJdfQ..<signature>"
  }
}
```

The fields are illustrative. The score and the cohort size would be issued again with each new cohort mean ([The formula](../annex/b-score.md#the-formula)), so a credential names the cohort it was scored in.

## The ledger the Protocol proposes

### Why the supply chain matters

A producer rarely knows the measured impacts of its suppliers' suppliers, and so declares industry averages, which each state's penalty ladder prices ([The penalty ladder and the non-declaration rate](../annex/d-vat.md#the-penalty-ladder-and-the-non-declaration-rate)). The Protocol proposes that each participant in a supply chain record its own verified impacts on a shared ledger, so that measured figures can pass from supplier to producer.

### Passing scores down the supply chain

Each semi-finished good or service would carry its own credential on the ledger, and a finished product would take in those of its components:

- a cotton supplier issues a credential for the cotton;
- a dyeing service issues one for the dyeing;
- the T-shirt maker takes in both and adds its own processes.

The same credentials could carry footprints beyond the product. The EU's methods already measure organisations: the Organisation Environmental Footprint, with its sector rules (OEFSRs), under Recommendation (EU) 2021/2279, covers a company or a site as a whole, and would stop a producer from showing one clean product while its other plants stay dirty. The Protocol proposes a third layer, which the EU has not defined: footprint rules for a process, such as dyeing, smelting or cutting, so that a facility certifies a process once and every product passing through it inherits verified primary data, with no study per product. Product, organisation and process together would be the complete measure. This paper uses the product layer only, because it is the one defined today.

#### A traceable history

The ledger would keep the history of each credential, so that a declaration changed after the fact could be seen and traced to who made it.

### Checking the rate at the till

The ledger would connect to the tax authorities' systems being built under [VAT in the Digital Age (ViDA)](https://taxation-customs.ec.europa.eu):

1. The retailer scans the product's passport.
2. The system checks the score's credential on the ledger.
3. The tax system returns the VAT rate of the product's IPI bin, under the state's current thresholds.
4. The sale is recorded at that rate.

### What stays private

The score would be public. The supply-chain figures behind it would stay encrypted, visible to the verifiers but not to competitors or shoppers, so that a producer does not disclose its recipe to prove its score.

### Why EBSI

- It is a public [blockchain infrastructure](https://ebsi.eu), started by the Commission with the Member States and now run by a consortium of Member States (EUROPEUM-EDIC).
- It runs on proof of authority, which uses little energy.
- It is built for services that cross borders, which a passport read in every Member State needs.
