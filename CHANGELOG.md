# Changelog

## 3.3.0 — Checks that compute instead of asking the model to look

- `consistency_check.py` (`phan-tich-so-lieu`) recomputes what a manuscript's printed numbers allow: n (%) against denominators, estimates against intervals, p against z/t/chi-square/F and against the interval, and GRIM. It reads .docx, Markdown and text, in Vietnamese or English notation, offline.
- `reference_check.py` (`quan-ly-trich-dan`) checks that each DOI/PMID exists, belongs to the cited work and carries no retraction notice. It sends nothing unless `--online` is given; "not found" is never reported as "fabricated". The online path is tested against simulated replies only.
- Round 1 of `tu-phan-bien` runs both. Findings that another reading could explain are questions, not errors.
- Added GAMER (AI-use reporting, 9 items) with a Vietnamese/English disclosure template, and an INSPECT-SR map (21 checks from the preprint; the official version is required at use).
- Marked Helsinki 2024 and ICH E6(R3) `STALE`: their 90-day check expired and the official pages could not be reached. Packaging, which had been blocked by this, works again.
- Added CI on Ubuntu and Windows, with source freshness as a separate job.
- Corrected contradictory skill counts in the READMEs.

## 3.2.0 — Topic understanding before writing

- Added `tim-hieu-de-tai`: on a first-time project MedRS starts a conversation that builds the author's background knowledge, research question, planned methods and expected results, checks understanding by asking back, and ends only on the author's own confirmation.
- Project README gains eleven fixed context sections (background literature table, agreed terms, open points, author decisions, 20–30-minute next steps); existing READMEs only receive missing sections, author text is never rewritten.
- `/medrs` routes unclear projects to the conversation first; 3.1 projects mid-revision get a one-line offer, and writers remind rather than block.
- Added paragraph-opening and p/CI phrasing suggestions (`kiem-van-phong/scripts/prose_patterns.py`) with shared rules for Results, Discussion and statistics.
- Conclusions follow three ideas; abstracts pass a stand-alone reader check; new thesis-to-article and journal-selection guidance; two-round review looks at disagreement first; quick-seed PubMed search for orientation.


## 3.1.0 — Revision continuity and final-artifact acceptance

- Added internal leader coordination, complete task plans, scoped author decisions, immutable output publishing and hash-bound content/presentation acceptance.
- Added question-led basic CK2 and institutional project profiles; advanced work requires methodological necessity or an explicit request.
- Improved compound-request routing and kept the single `/medrs` entrypoint.
- Added clinical-methods checks, keyed result validation and manuscript workflow-language inspection.
- Tightened Word refresh/visual evidence checks; existing render files alone cannot prove a visual review or successful field updates.
- Preserved author voice, removed mandatory novelty claims and allowed necessary local qualifications without repetitive limitations paragraphs.


## 3.0.0-rc.1 — Works for the author

- Added shared working principles that every skill links: the author's word is enough, ask as little as possible, do it the author's way, never invent (the one hard boundary, answered with a slot rather than a refusal), lead with strength, and keep drafts clean with one closing checklist.
- Merged manuscript validation into `tu-phan-bien`, now the single pre-submission reviewer; the installer retires the old skill and the legacy map routes its name. The inventory is 27 skills.
- Added six document-type profiles — Vietnamese article, international article, master's thesis, specialist thesis, doctoral dissertation, protocol — whose convention layer defines Discussion scope, analysis depth, literature comparison, section budgets and the placement of strengths and limitations, with an optional source-governed rule layer.
- Rebuilt the Discussion contract: argument paragraphs run finding, meaning, contribution, comparison, and limitations move into one strength-first section. Approval gates, pending audits and incomplete recommendation bases became checklist markers; "effect size" no longer trips the causal-language check.
- Ethics trusts author-stated approvals and no longer halts on overdue regulation sources.
- Interpretation leads with clinical meaning and effect size; the rules against significance-driven analysis remain.
- Added author style profiles measured from the author's own writing, used both to draft and to rewrite.
- Zotero citations now survive every edit through a token round-trip with a blocking audit, and new drafts can carry live `ZOTERO_ITEM` fields resolved read-only from the author's library. REF cross-references are preserved the same way.
- Descriptions now state what each skill does rather than what it refuses.

**Verification:** Tested against an author-supplied DOCX with Zotero Word citations: 166 item fields, one bibliography field, and both Zotero preference entries were preserved in a no-op round-trip, a one-paragraph edit, formatting, and structure application. All 238 citation URIs used the personal-library item form. Other URI forms and an interactive Zotero Word refresh remain unverified.

## 2.0.0-alpha.8 — Automatic Word numbering, prose rewriting, two-round self-review

- Added heading numbering and cross-reference mechanics to `dinh-dang-tai-lieu`: one multilevel numbering definition bound to `Heading 1`–`Heading 4`, per-object `SEQ` caption sequences numbered by chapter, and reference fields for every mention of a table, figure, section or appendix. Hand-typed numbers and hand-typed label-and-number strings in body text are now reported with their location, which is the usual cause of a thesis citing the wrong table after one is inserted.
- Extended `kiem-van-phong` from auditing into rewriting with `prose-rewriting.md`: sentence-rhythm variation, removal of formulaic scaffolding, inflated significance, vague attribution and chatbot artefacts. Rewriting may not touch numbers, citations, claim scope or quoted material, and every claim is re-checked against the claim–evidence table afterwards.
- Encoded the rule that hedging in medical writing is usually content rather than style: an observational association is never rewritten into a causal claim, and only redundant layers of hedging are cut. General-purpose rewriting advice gets this wrong and would introduce overclaiming.
- Softened the style gate's stance from refusing naturalness work altogether to improving prose while still refusing to score human-likeness, infer authorship, or optimise against AI detectors. Both upstream sources state the same goal.
- Added `tu-phan-bien`, which runs two independent self-review rounds on a hash-locked manuscript before any revision. The second round may not read the first, the manuscript may not change between rounds, and the two rounds use different lenses: evidence soundness, then a sceptical reader. Findings reconcile into agreed, single-round and contradictory states, and revision starts only after the author approves the list.

## 2.0.0-alpha.7 — Protocol, economic and animal-research reporting guidelines

- Added coverage manifests for PRISMA-P 2015 (26 identifiers, systematic review protocols), CHEERS 2022 (28, health economic evaluations) and ARRIVE 2.0 (21, animal research). CHEERS 2022 supersedes CHEERS 2013 and ARRIVE 2.0 supersedes ARRIVE 2010; both superseded editions are now excluded by the superseded-edition test.
- CHEERS 2022 was taken from its CC BY BMC Medicine co-publication because the BMJ edition is not retrievable; ARRIVE 2.0 is released under CC0, and attribution is retained anyway.
- `kiem-chuan-bao-cao` now routes eleven study designs across fourteen coverage manifests holding 411 checklist identifiers in total.
- Narrowed the ARRIVE routing trigger, which matched the ordinary English word "arrive" and would have pulled unrelated requests into guideline checking; a test now guards that.

## 2.0.0-alpha.6 — Four further reporting guidelines

- Added coverage manifests for SPIRIT 2025 (53 identifiers, trial protocols), STARD 2015 (34, diagnostic accuracy), COREQ 2007 (32, interview and focus-group research) and CARE 2013 (13, clinical case reports). SPIRIT 2025 supersedes SPIRIT 2013, which the superseded-edition test now also excludes.
- Encoded each instrument at the depth its licence allows. SPIRIT 2025 and STARD 2015 are CC BY 4.0, so their item wording is reproduced with attribution. CARE is CC BY-NC-ND 3.0 and COREQ is closed access, so both carry identifiers and item names only, with independently written operational prompts and no official wording; a test enforces that their licence fields say so.
- COREQ identifiers, domains and topic grouping were retrieved from the EQUATOR-hosted validated Portuguese translation because no open-access edition of the original exists; the provenance is recorded in the manifest and in ATTRIBUTION.md rather than implied.
- `kiem-chuan-bao-cao` now routes eight designs and states which manifests carry official wording and which carry independently written prompts, so an author knows when to consult the official document.

## 2.0.0-alpha.5 — Reporting-guideline coverage and time-to-event analysis

- Added `kiem-chuan-bao-cao`, which checks a manuscript against the reporting guideline matching its study design, item by item, and judges each item as reported, partially reported, not reported or not applicable with a required location in the manuscript.
- Added four source-governed coverage manifests retrieved from the primary statements on 2026-09-19 and reproduced under their CC BY licences with attribution: CONSORT 2025 (42 identifiers), STROBE 2007 (34), PRISMA 2020 (42) and TRIPOD+AI 2024 (52). CONSORT 2025 and TRIPOD+AI replace the superseded 2010 and 2015 editions, and a test keeps the superseded editions out of the package.
- Designs without an encoded manifest now return `GUIDELINE_UNAVAILABLE` and name the applicable statement, instead of being checked against a near-enough instrument.
- Added a time-to-event and prediction-model contract to `phan-tich-so-lieu` covering index-date and censoring definitions, competing risks, immortal-time bias, proportional-hazards checking, events-per-variable limits, and the rule that discrimination and calibration are reported together.
- Made context budgets read their thresholds from `config/canonical-skills.yaml` rather than duplicating them in code, and raised the aggregate description budget for the larger inventory.

## 2.0.0-alpha.4 — Citation management, publication figures, single-source releases

- Added `quan-ly-trich-dan`: read-only access to Zotero, BibTeX, RIS and CSL-JSON libraries with a declared backend, runtime field resolution, trash exclusion, and a retraction check that runs before any other verdict.
- Added citation-faithfulness verification judged per citation × claim across faithful, overstated, misattributed and unsupported, with a separate unverifiable state, and a statistic-provenance rule that treats a figure relayed by a review as misattributed.
- Added `bieu-do-cong-bo`: an evidence contract that must be settled before plotting, a claim-to-figure map covering survival, ROC, calibration, agreement, forest and funnel forms, and a publication QA pass covering grayscale, downscaling, colour accessibility and error-bar disclosure.
- Routed both new skills from the `/medrs` entrypoint and raised the canonical inventory to 26 accepted skills.
- Made releases single-source: the version is written only in `.claude-plugin/plugin.json` and propagated by `scripts/sync_version.py`, and the canonical skill count only in `config/canonical-skills.yaml`. The Cowork package name now follows the manifest version instead of a pinned filename, and packaging refuses to build while any carrier disagrees.
- Shortened installer staging directories, which had pushed staged skill paths past the 260-character Windows limit and broken installation under deep user profiles.

## 2.0.0-alpha.3 — Refresh-safe Word formatting

- Replaced direct run-level typography with an authoritative Word paragraph-style system covering body text, four heading levels, captions, tables, lists, TOC entries, lists of figures/tables, and bibliography output.
- Added refresh-safe field settings and post-refresh mechanical validation so regenerated TOCs and lists retain profile typography and line spacing.
- Added bounded content-weighted table column sizing, fixed OOXML table grids, and a dedicated table-text style.
- Added deterministic three-level automatic bullet numbering with controlled tab stops and hanging indents.
- Added an HMU style-carrier DOCX, a local Word COM field-refresh/PDF bridge, expanded QA guidance, idempotence checks, and Cowork packaging coverage.

## 2.0.0-alpha.2 — MedRS single entrypoint

- Renamed the canonical `co-van` router to `medrs`, exposed as `/medrs` on Claude-compatible hosts and `$medrs` on Codex.
- Added manifest-scoped retirement of renamed skills during upgrades so the old entrypoint is removed without touching user-owned skills.
- Renamed the Claude/Cowork plugin and regenerated the minimal Cowork upload package as MedRS.

## 2.0.0-alpha.1 — All 24 skills accepted

- Added a four-pass scoped academic-style gate with explicit integrity and authorship boundaries.
- Added traceable R/Stata analysis orchestration, backend-specific reproducibility contracts, execution-state schemas, artifact hashing, and hard refusals for significance-driven selection or fabricated output.
- Added citation-network mode requirements to the planned literature-retrieval vertical.
- Added the complete article-writing vertical: document orchestration, Introduction, thematic review, verified Results, source-bounded Discussion reverse engineering, conclusions, abstract lifecycle, and artifact-level manuscript validation.
- Added reproducible literature retrieval and evidence synthesis, including source-dated query logs, lawful-access states, typed citation networks, correction/retraction relations, GraphML export, contradiction retention, and hard systematic/meta-analysis readiness gates.
- Added source-traceable RoB 2, GRADE and GRADE-CERQual appraisal contracts with exact identifier coverage and unresolved-evidence safeguards.
- Added an executable HMU thesis semantic-structure profile, author-approved DOCX reordering, source-overwrite protection, and validation of the generated artifact.
- Added host-aware Word mechanics with source-governed HMU styles, margins, fields, page-number restart declarations, generated-artifact inspection, and explicit visual-validation limits.
- Added traceable peer review, point-by-point response matrices, revision commitments, numeric propagation checks, thesis examination, and hash-triggered re-review.
- Added six offline acceptance exemplars covering protocol, journal article, systematic review, qualitative synthesis, meta-analysis readiness failure, and HMU thesis handling.
- Added repository-first PowerShell install, update, doctor and manifest-scoped uninstall workflows for Codex, Claude Code and generic Agent Skills directories, plus a parameterized web bootstrap with optional archive checksum pinning.

## 2.0.0-alpha.1 — Slice 1

- Added six canonical foundation/protocol skills and a generated portable skill index.
- Added Research Passport creation, validation, author confirmation, and safe intake of existing DOCX/Markdown/text projects.
- Added protocol design and prespecified sample-size/analysis boundaries.
- Added source-verified ethics/data-governance routing with freshness and exact-scope manifests.
- Added distinct Vietnamese and English academic locale profiles and protocol/completed-study Methods contracts.
- Added offline end-to-end acceptance, capability probing, deterministic packaging, and support for a separately supplied, uninstalled 1.3.0 rollback archive.
- Recorded official HMU sources and deferred executable profile encoding to Slice 4.

## 2.0.0-alpha.1 — unreleased

- Begin the greenfield foundation-and-protocol slice.
- Add repo-first Claude marketplace packaging and portable agent entry instructions.
- Add Research Passport, source freshness, context-budget validation, and in-progress project intake.
- Keep legacy skill names outside discovery descriptions.
