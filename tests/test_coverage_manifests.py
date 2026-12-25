from pathlib import Path

from medical_research_skills_vn.coverage import load_coverage_manifest, validate_coverage_manifest


ROOT = Path(__file__).parents[1]


def test_rob2_manifest_covers_all_five_domains_and_twenty_two_questions():
    manifest = load_coverage_manifest(ROOT / "coverage/rob2-parallel-2019.yaml")
    assert manifest["version"] == "22 August 2019"
    assert set(manifest["domains"]) == {"D1", "D2", "D3", "D4", "D5"}
    assert manifest["expected_ids"] == [
        "1.1", "1.2", "1.3",
        "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7",
        "3.1", "3.2", "3.3", "3.4",
        "4.1", "4.2", "4.3", "4.4", "4.5",
        "5.1", "5.2", "5.3",
    ]
    assert manifest["implemented_ids"] == manifest["expected_ids"]
    assert all(item["operational_prompt"] and item["source_locator"] for item in manifest["items"])
    assert validate_coverage_manifest(manifest) == []


def test_grade_and_cerqual_manifests_cover_every_adopted_component():
    grade = load_coverage_manifest(ROOT / "coverage/grade-interventions-6.5.1.yaml")
    cerqual = load_coverage_manifest(ROOT / "coverage/cerqual-2018.yaml")
    assert grade["expected_ids"] == [
        "risk_of_bias", "inconsistency", "indirectness", "imprecision", "publication_bias",
        "large_effect", "dose_response", "residual_confounding",
    ]
    assert cerqual["expected_ids"] == [
        "methodological_limitations", "coherence", "adequacy", "relevance"
    ]
    assert validate_coverage_manifest(grade) == []
    assert validate_coverage_manifest(cerqual) == []


def test_reporting_guideline_manifests_are_current_and_fully_covered():
    expected_counts = {
        "coverage/consort-2025.yaml": 42,
        "coverage/spirit-2025.yaml": 53,
        "coverage/strobe-2007.yaml": 34,
        "coverage/prisma-2020.yaml": 42,
        "coverage/tripod-ai-2024.yaml": 52,
        "coverage/stard-2015.yaml": 34,
        "coverage/coreq-2007.yaml": 32,
        "coverage/care-2013.yaml": 13,
        "coverage/prisma-p-2015.yaml": 26,
        "coverage/cheers-2022.yaml": 28,
        "coverage/arrive-2-0.yaml": 21,
        "coverage/gamer-2025.yaml": 9,
    }
    for relative, count in expected_counts.items():
        manifest = load_coverage_manifest(ROOT / relative)
        assert validate_coverage_manifest(manifest) == [], relative
        assert len(manifest["expected_ids"]) == count, relative
        assert manifest["implemented_ids"] == manifest["expected_ids"], relative
        assert manifest["caller"] == "skills/kiem-chuan-bao-cao/SKILL.md", relative


def test_restrictively_licensed_guidelines_state_that_no_wording_is_reproduced():
    for relative in ("coverage/coreq-2007.yaml", "coverage/care-2013.yaml", "coverage/gamer-2025.yaml",
                     "coverage/inspect-sr-2025-preprint.yaml"):
        licence = load_coverage_manifest(ROOT / relative)["license"]
        assert "no official wording" in licence, relative
        assert "independently written" in licence, relative


def test_inspect_sr_map_is_marked_as_a_preprint_that_needs_the_official_tool():
    manifest = load_coverage_manifest(ROOT / "coverage/inspect-sr-2025-preprint.yaml")
    assert validate_coverage_manifest(manifest) == []
    assert len(manifest["expected_ids"]) == 21
    assert [sum(i.split(".")[0] == d for i in manifest["expected_ids"]) for d in "1234"] == [3, 5, 2, 11]
    assert manifest["status"] == "SOURCE_MAPPED" and manifest["official_tool_required_at_use"] is True
    assert "Preprint" in manifest["version"] and "e101727" in manifest["final_publication"]


def test_superseded_reporting_guidelines_are_not_shipped():
    shipped = {path.name for path in (ROOT / "coverage").glob("*.yaml")}
    for superseded in (
        "consort-2010.yaml",
        "tripod-2015.yaml",
        "spirit-2013.yaml",
        "cheers-2013.yaml",
        "arrive-2010.yaml",
    ):
        assert superseded not in shipped


def test_manifest_rejects_named_only_or_missing_items():
    manifest = load_coverage_manifest(ROOT / "coverage/rob2-parallel-2019.yaml")
    manifest["items"][0]["operational_prompt"] = ""
    manifest["implemented_ids"] = manifest["implemented_ids"][:-1]
    issues = validate_coverage_manifest(manifest)
    assert "COVERAGE_MISMATCH" in issues
    assert "ITEM_CONTENT_MISSING:1.1" in issues

