---
name: danh-gia-chat-luong-bang-chung
description: "Đánh giá nguy cơ sai lệch/chất lượng bằng RoB 2, ROBINS, JBI, QUADAS, AMSTAR; độ chắc chắn bằng GRADE/CERQual. Appraises bias and certainty. Không thay kiểm chuẩn báo cáo."
metadata:
  version: 3.2.0
  role: leaf
  locale: [vi, en]
  document_types: [protocol, thesis, dissertation, journal-article, review]
---

# Đánh giá chất lượng bằng chứng

Follow the shared [working principles](../medrs/references/working-principles.md).
For analytical cross-sectional or prevalence targets read [references/jbi-use-contract.md](references/jbi-use-contract.md) and its exact coverage manifests; load the official tool at use time.
For nonrandomized intervention or diagnostic accuracy targets read [references/observational-current-tools.md](references/observational-current-tools.md); distinguish draft ROBINS-I V2 and current QUADAS-3 from protocol-pinned legacy tools.
For exposure effects or review methodology read [references/exposure-and-review-tools.md](references/exposure-and-review-tools.md). All expanded instruments use its hash-bound original loader, not memory-only checklists.

For trustworthiness of randomised trials in a systematic review read [references/inspect-sr-use-contract.md](references/inspect-sr-use-contract.md).

Read [references/appraisal-routing.md](references/appraisal-routing.md) first. For RoB 2, also read [references/rob2-use-contract.md](references/rob2-use-contract.md) and `../../coverage/rob2-parallel-2019.yaml`. For certainty of quantitative intervention effects, read [references/grade-certainty.md](references/grade-certainty.md) and `../../coverage/grade-interventions-6.5.1.yaml`. For qualitative review findings, read [references/cerqual-confidence.md](references/cerqual-confidence.md) and `../../coverage/cerqual-2018.yaml`.

Choose the framework from the study and inference target, not from the preferred output label. Define the result, outcome or review finding before judging it. Record the source used for every answer. Missing protocols, analysis plans, reports or result-specific evidence remain `UNRESOLVED`; they are never reconstructed from memory.

For RoB 2, complete every applicable signalling-question identifier, retain NI where justified, and use the official algorithm/version for domain and overall judgments. This plugin's summaries are navigation aids, not a replacement for the licensed official workbook. For GRADE and CERQual, explain each domain/component and the resulting direction of concern. Do not auto-rate an RCT high or treat study-level appraisal as outcome-level certainty.

Return framework/version, target of inference, evidence locators, item-level answers, domain judgments, official-tool provenance, unresolved items, overall judgment with rationale, sensitivity implications, and handoff to `tong-hop-bang-chung` or `tu-phan-bien`.
