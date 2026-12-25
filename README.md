# MedRS 3.3

Comprehensive-upgrade branch: implementation and acceptance are in progress.
This checkout is not a newly accepted release. See [source/capability gaps](docs/source-gaps.md).

This release contains all 29 canonical medical-research skills, including an internal leader for complete task plans, revision continuity and final-artifact acceptance. It supports protocol design, R/Stata, writing, evidence work, Word/Zotero, two-round review, and basic question-led CK2 and institutional projects alongside theses, dissertations and articles.

All 29 skills are indexed in `skills/index.json`. Old MedRS versions must remain uninstalled while this package is active. The license is CC BY-NC 4.0; commercial use may require separate permission and legal review.

Start with `skills/medrs/SKILL.md`. Non-Claude agents can enumerate the present skills from the generated `skills/index.json`.

The single user-facing entrypoint is `/medrs` on Claude-compatible hosts and `$medrs` in Codex. The other 28 skills are internal handoff targets. Compound requests retain every task, not just the last one. Confirmed decisions are reused; meaningful unresolved conflicts are asked once. [Upgrade details](docs/medrs-3.1-upgrade.md).

Acceptance checks the actual final artifact, not just a script's settings. Content, plain prose, scope and Word presentation evidence must match the saved file's hash. Missing field-refresh or visual capability means unverified, never a simulated pass. Statistical checks match variable, indicator, denominator, group, time pair, test and adjustment—not p-values alone. Basic profiles do not replace an institution's official submission rules.

Source freshness is explicit: TT43/2024/TT-BYT remains quarantined as `STALE` pending a successful official current-status recheck; the package does not certify current legal compliance from this historical source.

Build and capability commands:

```text
python scripts/build_index.py --check
python scripts/capability_probe.py
```

The capability probe advertises R, Stata, Word COM, LibreOffice UNO, or DOCX support only when runtime evidence is present. Missing runtimes produce code or an explicit unavailable/unperformed state, never a simulated execution claim.

HMU note: the master's source linked by the 2026 defense page is registered.
Official acceptance additionally requires the actual applicable original;
metadata alone is insufficient. CKII/BSNT presentation originals remain
blocked. OOXML checks do not certify visual pagination.

## Check numbers and references

```text
python skills/phan-tich-so-lieu/scripts/consistency_check.py document ban-thao.docx
python skills/quan-ly-trich-dan/scripts/reference_check.py ban-thao.docx
```

The first recomputes what the printed numbers allow (n/%, confidence intervals, p). The second lists DOIs and PMIDs; add `--online` to look them up in Crossref, doi.org and PubMed. Both report contradictions, not proof that the data or citations are right.

## Install

In Claude Code:

```text
/plugin install medrs --marketplace anhtu604/medrs
```

From a local clone on Windows:

```powershell
.\install.ps1 -Targets codex,claude
.\doctor.ps1 -Targets codex,claude
```

The installer validates the exact declared skill inventory before mutation, stages each target, preserves a managed manifest, and restores the previous managed paths if activation fails. `uninstall.ps1` removes only paths listed by that manifest.

Install the current public release from GitHub:

```powershell
irm https://raw.githubusercontent.com/anhtu604/medrs/main/install/web.ps1 | iex
```

Inspect the downloaded script before piping it to `iex`. Override `MEDICAL_RESEARCH_SKILLS_REPO` only for a fork. For a reproducible install, invoke the downloaded script block with a commit SHA in `-Ref` and the downloaded archive's `-ArchiveSha256`.

Targets `codex`, `claude`, and `generic` install into local `.codex/skills`, `.claude/skills`, and `.agents/skills`. This does not make local files discoverable to ChatGPT web, Claude Chat, or a remote Cowork sandbox; those surfaces require their own published plugin/app adapter.

For Claude Cowork manual installation, run `python scripts/package_plugin.py`; it validates the skills, refuses to build while any version carrier disagrees with `.claude-plugin/plugin.json`, and writes `dist/medrs-cowork-<version>.zip` plus its `.sha256`. Upload that ZIP from the Claude organization plugin settings. The upload contains only the Cowork manifest, every canonical skill, shared coverage/profile/schema resources, public documentation, and the HMU Word style carrier.

Word formatting is style-driven: named TOC/list/bibliography styles, bounded
content-weighted table columns and deterministic list numbering. New TOCs
use importable complex fields, not an empty simple field. On local Windows,
Word COM requires Word and its bridge. On an UNO-capable surface use
`skills/dinh-dang-tai-lieu/scripts/refresh_uno.py` with that surface's UNO
Python and LibreOffice executable. The helper saves to new files, reopens
the saved index and records hashes; it does not certify appearance or
protected-part fidelity. Post-refresh integrity and styles must pass
separately. Local UNO smoke refreshed a two-page fixture, but post-refresh
style/strict-preservation checks found unresolved drift; no final Word
acceptance is claimed. Missing runtime/render evidence remains explicit.

## Zotero citations

Citations inserted with the Zotero Word plugin survive MedRS edits. To edit a draft or add citations yourself:

```powershell
python skills/quan-ly-trich-dan/scripts/zotero_roundtrip.py export draft.docx --out paragraphs.json
```

In `paragraphs.json`, edit the `text` values of paragraphs marked `editable: true`. Keep each existing `⟦Z:n⟧` or `⟦F:n⟧` field token exactly once; insert a new citation with a Zotero item key such as `⟦cite:ABCD2345⟧`. See the [Zotero field contract](skills/quan-ly-trich-dan/references/zotero-field-contract.md).

```powershell
python skills/quan-ly-trich-dan/scripts/zotero_roundtrip.py apply draft.docx paragraphs.json --out revised.docx --zotero-db "$env:USERPROFILE\Zotero\zotero.sqlite"
```

Then open `revised.docx` in Word and click **Zotero → Refresh**.

## Writing in your own voice

Build a style profile from three to five documents you wrote and keep it beside the Research Passport:

```powershell
python skills/kiem-van-phong/scripts/style_profile.py --author "Tên" --out author-style-profile.json bai-bao-1.docx luan-van.docx
```

## Upgrading from 2.0.0-alpha.8

`kiem-chung-ban-thao` is merged into `tu-phan-bien`; reinstalling retires it. Research Passports need no change.

## Validation

Validation commands:

```text
claude plugin validate . --strict
python scripts/validate_skills.py
python scripts/sync_version.py --check
python -m pytest -q
python tests/eval_runner.py --offline
```

To cut a release, edit the version in `.claude-plugin/plugin.json` only, then run `python scripts/sync_version.py` to propagate it to `pyproject.toml`, the package `__version__`, and every skill's frontmatter.
