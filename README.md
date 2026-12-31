# Link Atlas

[Live review desk](https://harsh23kashyap.github.io/link-atlas/) · [Repository](https://github.com/Harsh23Kashyap/link-atlas)

A threshold review desk for fuzzy linkography. Across 24 authored traces, MiniLM kept the same three selected moves across seven thresholds in 11 of 48 episode/direction combinations. A finer numerical interval analysis found no changes missed by that grid. This is sensitivity evidence, not a judgment of human creativity.

The application pairs the graph with move text, score curves, tie-aware selection, copy/paraphrase variants, notes and exact-state exports. A local matrix desk lets a reviewer inspect precomputed similarities without uploading input. It does not embed text in the browser.

- [Study and limits](FINDINGS.md)
- [Prospective protocol](PROTOCOL.md)
- [Frozen inputs](FREEZE.json)
- [Initial dependency failure and repair](TECHNICAL_AMENDMENT.md)
- [First/fresh reproduction](results/reproduction-proof.json)
- [Application checks and remaining gaps](QA.md)

## Reproduce

Python 3.12 and Node are required. Install requirements-runtime-lock.txt in a fresh virtual environment. The first requirements-lock.txt is preserved as the initial environment that failed to import requests.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-runtime-lock.txt
.venv/bin/python check.py results/first
.venv/bin/python check.py results/fresh
python3 check_website.py
node check_browser_math.mjs
python3 -m http.server 4628 --bind 127.0.0.1 --directory website
```

To collect again, acquire sentence-transformers/all-MiniLM-L6-v2 revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` using your normal Hugging Face tooling. The collector requires the exact cached snapshot and runs offline on CPU; it never substitutes another checkpoint or downloads remote executable code. Use a new output directory and preserve the original outputs.

```sh
HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false .venv/bin/python collect.py results/reproduction
.venv/bin/python analyze.py results/reproduction
.venv/bin/python check.py results/reproduction
```

`summarize_variants.py` checks the declared move 9 reference-rank comparison for the saved first/fresh runs. Model weights and third-party code are not bundled. Vector and matrix output is included for independent inspection; saved data validation does not require downloading the model.

## Source

Amy Smith, Barrett R. Anderson, Jasmine Tan Otto, Isaac Karth, Yuqian Sun, John Joon Young Chung, Melissa Roemmele and Max Kreminski. Fuzzy Linkography: Automatic Graphical Summarization of Creative Activity Traces. C&C 2025. [Paper](https://arxiv.org/abs/2502.04599v2), [original implementation](https://github.com/mkremins/fuzzy-linkography).

This repository contains an independent implementation and authored traces. The upstream source was inspected at revision `4f6f4634dafb68dba60297e7c161c496a6407511`. No upstream license was present in that inspected tree; its code, data, paper PDF and figures are not redistributed. Original participant results are not reproduced. No advising availability or research partnership is implied.
