# Manuscript validation contract

Validation states are `PASS`, `REVISE`, `BLOCKED_SOURCE`, `BLOCKED_CONFLICT`, and `AUTHOR_APPROVAL_REQUIRED`. A pass names the actual artifact hash and all profiles/checklists used. Unsupported adapters and unavailable checks remain visible; they are not skipped as passes.

Compare each manuscript number and substantive claim with its Results artifact, source, or approved reasoning record. Compare design, population, dates, eligibility, sample flow, outcomes, models, denominators, estimates, uncertainty, missingness, harms, conclusions, registration, funding, and disclosures across title/abstract/text/tables/figures/supplements. Report both conflicting values and locators.

Run two mechanical checks first when Python exists: `../../phan-tich-so-lieu/scripts/consistency_check.py document` for printed numbers and `../../quan-ly-trich-dan/scripts/reference_check.py` for reference identity (offline unless the author agrees to a lookup). Open the cited cell or reference before reporting a finding. Neither result replaces comparison with the original output or reading the source; when they cannot run, list the check as not performed.

Load only the reporting guideline matching the confirmed design and article type. A named guideline is not enough: its coverage manifest must pass item/subitem identifiers, official source, version, license, last verification, freshness, and explicit caller checks. A missing item blocks guideline completion.

