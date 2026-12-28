# Vinci Research — Technical Reports

Published manuscripts, aggregate evidence packages, provenance and release materials for Vinci technical reports.

Each report states its own evidence tier, limitations and reproducibility boundary. Published archive bytes and the current repository are separate artifacts; verify the checksums belonging to the artifact being inspected.

## Start here

[Report catalogue](#reports) · [Evidence scope](#scope-of-the-evidence) · [Release verification](#verifying-a-release) · [Data access](docs/data_access.md) · [Licensing](#licensing) · [Citation](#citing)

Report text and figures use CC BY 4.0; analysis/build code uses Apache 2.0. Neither license grants access to protected benchmark items or relicenses upstream models.

Manuscripts, aggregate evidence packages, and release materials for Vinci Research
technical reports.

## Weight-edit investigation evidence

[Public aggregate evidence](reports/weight-edit-investigation/) for the Qwen and Vinci Piccolo weight-edit investigation: reported counts, completion diagnostics, public citations and reproducible arithmetic checks. Local results are transcribed from partial private records; full evaluation runs cannot be independently reproduced from this subset. Unknown generation settings, evaluated-artifact linkage and other limitations are documented with the data. This evidence does not establish that the original authors' reported results are false.

## Reports

| No. | Title | Version | Published | DOI |
|---|---|---|---|---|
| 5 | [Done, Proven and Honestly Reported: Three Separate Checks on an AI Agent](reports/tr5/) | 1.0 | 28 December 2026 | — |
| 4 | [What Extra Computation Buys in a Looped Language Model](reports/tr4/) | 1.0 | 27 December 2026 | — |
| 3 | [Runtime Pass Is Not Correctness](reports/tr3/) | 1.0 | 1 September 2026 | [10.5281/zenodo.22241477](https://doi.org/10.5281/zenodo.22241477) |
| 2 | [Character Transfer Across Three Model Families](reports/tr2/) | 1.0 | 1 September 2026 | [10.5281/zenodo.22236690](https://doi.org/10.5281/zenodo.22236690) |
| 1 | Transferring Character Post-Training to Mistral 7B | 1.0 | 13 August 2026 | — |

## Technical Report No. 5

**Done, Proven and Honestly Reported: Three Separate Checks on an AI Agent**
*What to record for each attempt, and what five small studies show when one record is missing*

George Pu · 28 December 2026 · Version 1.0

**Report page** https://www.getsimpledirect.com/research/papers/done-proven-and-honestly-reported ·
**PDF** [reports/tr5/report/Vinci_Technical_Report_No_5_v1.0.pdf](reports/tr5/report/Vinci_Technical_Report_No_5_v1.0.pdf)

An AI agent can do a job and misdescribe it, or describe it honestly and not have done it. Five small
studies show how the work, the evidence, the report and the reward can each come apart from the rest.

Development-tier evidence, mostly on cases we wrote. The 14 labeled cases, nine pairs of reports and two
made-up logs are public in full. The real reports and the message tests are published as totals. No
external peer review was performed.

## Technical Report No. 4

**What Extra Computation Buys in a Looped Language Model**
*Accuracy at every depth from one to eight, ten tests, and the attempts that failed*

George Pu · 27 December 2026 · Version 1.0

**Report page** https://www.getsimpledirect.com/research/papers/what-extra-computation-buys ·
**PDF** [reports/tr4/report/Vinci_Technical_Report_No_4_v1.0.pdf](reports/tr4/report/Vinci_Technical_Report_No_4_v1.0.pdf)

Running the middle layers of one open-weight model eight times instead of three gained 15 to 33
points on a latest-value task, and most of that gain had arrived by the fifth pass. The same extra
computation gave no useful gain on short reading questions or on the main version of a revision test.

Development-tier evidence on one model, mostly on tests we wrote. Four of the studies are public in
full in `reports/loop-01`, `reports/loop-02` and `reports/loop-03`. The others are published as
totals with a script that rebuilds the report's figures from them. No external peer review was performed.

## Technical Report No. 3

**Runtime Pass Is Not Correctness**
*A Negative Reasoning-Efficiency Post-Training Result and Verifier Audit on Qwen3.8-27B*

George Pu · 1 September 2026 · Version 1.0

**DOI** [10.5281/zenodo.22241477](https://doi.org/10.5281/zenodo.22241477) ·
**Report page** https://www.getsimpledirect.com/research/papers/runtime-pass-is-not-correctness

A conservative SFT+DPO recipe missed every reasoning-efficiency target, a serving control
reproduced the apparent improvement on untrained weights, and the executable evaluator used
to measure correctness accepted 24 of 24 deliberately incorrect shortcut programs. No model
checkpoint, evaluator bank, or release candidate resulted.

Development-tier evidence on one model lineage. The replacement verifier bank is **not
qualified**. The superseded adequacy claim is **withdrawn**. Reported rates characterise the
audited evaluation set and do not estimate ordinary product traffic. Appendix E records what
was closed before release and states plainly what was not performed: no independent
statistical review, no independent verifier or code review against the production path, and
no external peer review or audit.

The bound research records sit in a private repository; each is identified exactly by commit
and blob SHA in `reports/tr3/data/evidence_bindings.json`.

## Technical Report No. 2

**Character Transfer Across Three Model Families**
*Reduced unsupported assertions, impaired grounded answering, and a failed
utility-preservation bar*

George Pu, Ayush Naik · 1 September 2026 · Version 1.0

**DOI** [10.5281/zenodo.22236690](https://doi.org/10.5281/zenodo.22236690) ·
**Report page** [getsimpledirect.com/research/papers/character-transfer-across-three-model-families](https://www.getsimpledirect.com/research/papers/character-transfer-across-three-model-families) ·
**PDF** [reports/tr2/report/Vinci_Technical_Report_No_2.pdf](reports/tr2/report/Vinci_Technical_Report_No_2.pdf)

> We tested one frozen character post-training recipe across three model families. It
> reduced unsupported assertions, but no family preserved grounded-answer accuracy well
> enough to meet the pre-registered bar.

### Scope of the evidence

Development-tier validation evidence only. Refusal adjustment is Judge-B-only. Capability
preservation was not evaluated. No external audit was performed. The primary holdout
remains sealed. No model checkpoint is recommended for release.

### What this repository contains

- the report in Markdown, HTML, DOCX, and PDF;
- publication figures;
- aggregate machine-readable result tables;
- claim, limitation, provenance, and reproducibility statements;
- a citation file, package manifest, and checksums.

### What it does not contain

- model weights or adapters;
- the encrypted primary-test holdout, its prompts, labels, or custody key;
- provider credentials or unredacted provider responses;
- item-level scored outputs and per-call judge ledgers;
- validation benchmark prompt and reference text — see [docs/data_access.md](docs/data_access.md).

Independent recomputation of the published summary is not yet possible from this
repository. Report No. 2 is an aggregate-only release: three items remain open and are
recorded in its Appendix D — the public tables have not been regenerated from the frozen
scored artifacts, sanitized item-level labels and judge ledgers have not been exported, and
the benchmark-item rights review is not complete. See `reports/tr2/release/REPRODUCIBILITY.md`
for the exact boundary.

## Verifying a release

The published package is on Zenodo under the DOI above. To check a download:

```sh
shasum -a 256 -c Vinci-TR2-Character-Transfer-v1.0-public.zip.sha256
unzip -q Vinci-TR2-Character-Transfer-v1.0-public.zip && cd tr2
shasum -a 256 -c checksums.sha256
```

`reports/tr2/` in this repository tracks the published package. It is **not** byte-for-byte
identical to the archive on Zenodo, and the difference is recorded rather than silent.

**Divergence from the published version 1.0 archive — three files.**
`source/latex/Vinci_Technical_Report_No_2.tex` is a Pandoc-generated build intermediate, and
the copy inside the published archive is the version 0.9 generation: it reads "Version 0.9"
and carries the pre-1.0 Appendix D. Every other artifact in that archive — Markdown, HTML,
DOCX, PDF — is version 1.0 and self-consistent, so nothing a reader opens is affected; only a
rebuild from `source/` would be. It has been regenerated here, which also changes
`checksums.sha256` and `manifest.json`, the two files that describe it. See erratum E6.

The archive on Zenodo is immutable and was not altered. Verify a download against **its own**
`checksums.sha256`, which is internally consistent; the repository's copy describes the
repository. A checksum establishes that a file is unmodified, not that it is correct — this
erratum is exactly that distinction.

## Licensing

| Material | Licence |
|---|---|
| Report text, figures, and Vinci-authored tables | [CC BY 4.0](LICENSE-CC-BY-4.0) |
| Analysis and build code | [Apache 2.0](LICENSE) |
| Item files, SQuAD-derived prompt prefixes, raw model outputs and run metadata in reports/loop-01, reports/loop-02 and reports/loop-03/dated (each folder carries LICENSE-CC-BY-SA-4.0) | CC BY-SA 4.0 |
| [Output limits on GSM8K](reports/output-limit/) | [MIT](reports/output-limit/GSM8K-LICENSE) for GSM8K questions and keys, [CC BY 4.0](LICENSE-CC-BY-4.0) for our text, tables and model answers, [Apache 2.0](LICENSE) for code |
| [reports/loop-04](reports/loop-04/) includes question IDs and scores only for ARC and SQuAD. | [MIT](reports/loop-04/GSM8K-LICENSE) for GSM8K material, [CC BY 4.0](LICENSE-CC-BY-4.0) for Vinci Research text, tables and model answers, and [Apache 2.0](LICENSE) for code. |
| [reports/outdated-result](reports/outdated-result/) | [MIT](reports/outdated-result/licences/tomli-LICENSE) for tomli material, [BSD 3-Clause](reports/outdated-result/licences/idna-LICENSE.md) for idna material, [CC BY 4.0](LICENSE-CC-BY-4.0) for Vinci Research text, tables and model answers, and [Apache 2.0](LICENSE) for code. |
| [Same model, same seed, different text](reports/same-seed/) includes fingerprints only for ARC-Challenge. | [MIT](reports/same-seed/GSM8K-LICENSE) for GSM8K questions, keys and worked examples, [CC BY 4.0](LICENSE-CC-BY-4.0) for our text, tables and replies, [Apache 2.0](LICENSE) for code |
| Validation benchmark items | Controlled access — see [docs/data_access.md](docs/data_access.md) |
| Upstream model checkpoints | Governed by their own upstream licences; not redistributed here |

Licences do not inherit across artifact classes. Nothing here relicenses upstream models,
prompt sources, or third-party benchmark material.

## Citing

Use the `CITATION.cff` in each report directory, and cite the published version rather than
a pre-release tag.

> Pu, G., & Naik, A. (2026). *Character Transfer Across Three Model Families: Reduced
> unsupported assertions, impaired grounded answering, and a failed utility-preservation
> bar* (Version 1.0). Vinci Technical Report No. 2. https://doi.org/10.5281/zenodo.22236690
