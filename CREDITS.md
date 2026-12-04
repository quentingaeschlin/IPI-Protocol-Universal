# Credits

Everyone whose work went into *The IPI Protocol*, the whitepaper, its annexes and the code behind its figures: the
AI systems, data and methods, and projects below. This file is the work's contributors statement. Each entry: name
and link, licence, and what it did for this work.

## AI systems

- [Claude, by Anthropic](https://www.anthropic.com/claude) · proprietary service · wrote the whitepaper and revised the annexes with the author, wrote much of the code, and set up the repository, its checks and its house style
- [Gemini, by Google](https://gemini.google.com) · proprietary service · research and advice through the author's conversations, and an adversarial review of the proposal
- [Mistral Le Chat, by Mistral AI](https://chat.mistral.ai) · proprietary service · early input on the method and on the EU's PEF, through the author's conversations
- [ChatGPT, by OpenAI](https://chatgpt.com) · proprietary service · early input on the proposal, through the author's conversations
- [Qwen3-Coder-30B-A3B-Instruct, by Qwen (Alibaba)](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct) · Apache-2.0 · implemented the scoring, the synthetic cohorts and the batteries category, test first, and drafted annexes C, D and E, run locally
- [Qwen3.6-27B and Qwen3.8-27B, by Qwen (Alibaba)](https://huggingface.co/Qwen/Qwen3.6-27B) · Apache-2.0 · source research, the count of multi-rate VAT and GST countries, and the drafts of annexes B and K, run locally
- [Qwen3-Coder-Next, by Qwen (Alibaba)](https://huggingface.co/Qwen/Qwen3-Coder-Next) · Apache-2.0 · peer and critical reviews of the whitepaper, run locally
- [DeepSeek-V4-Flash, by DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash) · MIT · the first critical review of the proposal, run locally
- [Qwen3.8-Flash-Next, by Qwen (Alibaba)](https://huggingface.co/Qwen/Qwen3.8-Flash-Next) · Qwen Community License 1.0 (not an open-source licence) · the second critical review, a cold read of the opening pages and a peer review of the whitepaper, run locally

## Data and methods

- [Product Environmental Footprint (PEF) method and the Environmental Footprint 3.1 factors, by the European Commission](https://green-forum.ec.europa.eu/environmental-footprint-methods_en) · the scoring method the IPI follows, its normalisation and weighting factors
- [Product Environmental Footprint Category Rules (PEFCRs), by the European Commission](https://green-forum.ec.europa.eu/environmental-footprint-methods_en) · the representative products the cohorts are drawn around

Every other source, and the provenance of every data file, is listed in Annex J, [Sources and data](annex/j-sources.md).

## Open source

- [Python](https://www.python.org) · PSF-2.0 · the code
- [pytest](https://pytest.org) · MIT · runs the tests · ids: `pytest`
- [PyYAML](https://pyyaml.org) · MIT · reads the configuration · ids: `PyYAML`
- [Pygments](https://pygments.org) · BSD-2-Clause · highlights pytest's output · ids: `Pygments`
- [colorama](https://github.com/tartley/colorama) · BSD-3-Clause · colours pytest's output on Windows · ids: `colorama`
- [iniconfig](https://github.com/pytest-dev/iniconfig) · MIT · reads pytest's configuration · ids: `iniconfig`
- [packaging](https://github.com/pypa/packaging) · Apache-2.0 or BSD-2-Clause · version handling for pytest · ids: `packaging`
- [pluggy](https://github.com/pytest-dev/pluggy) · MIT · pytest's plugin system · ids: `pluggy`
- [typing_extensions](https://github.com/python/typing_extensions) · PSF-2.0 · typing backports used by the test tools · ids: `typing_extensions`
- [Quarto](https://quarto.org) · MIT · renders the whitepaper, the annexes and the dossier
- [Typst](https://typst.app) · Apache-2.0 · typesets the dossier
- [Libertinus](https://github.com/alerque/libertinus) · OFL-1.1 · its typefaces
- [llama.cpp](https://github.com/ggml-org/llama.cpp) · MIT · runs the local models
- [Unsloth](https://unsloth.ai) · Apache-2.0 · the GGUF quantisations of the large models
- [Gitea](https://about.gitea.com) · MIT · hosts the work: every draft, issue and review

## Other tools and services

- [GitHub](https://github.com) · proprietary service · hosts the public copy
- [Hugging Face](https://huggingface.co) · proprietary service · hosts the models
