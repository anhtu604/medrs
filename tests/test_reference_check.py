"""Reference identity checks against fake registries. No network; every record is invented."""

import json
from pathlib import Path
import runpy
import subprocess
import sys

from docx import Document
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/quan-ly-trich-dan/scripts/reference_check.py"
M = runpy.run_path(str(SCRIPT))
TITLE = "Salt intake and stroke recurrence in rural clinics: a cohort study"
REF = f"Tran A, Le B. {TITLE}. J Test Med. 2021;4(2):10-19. doi:10.5555/abc.123."


def crossref(title=TITLE, year=2021, family="Tran", **extra):
    return 200, {"message": {"title": [title], "issued": {"date-parts": [[year]]}, "author": [{"family": family}],
                             "DOI": "10.5555/abc.123", **extra}}


def check(text, replies, **options):
    sent = []

    def fetch(url):
        sent.append(url)
        return next((reply for part, reply in replies.items() if part in url), (None, None))

    result = M["check_reference"](M["parse_reference"](text, "1"), fetch, **options)
    return result, sent


@pytest.mark.parametrize(("reply", "state"), [
    (crossref(), "MATCHED"),
    (crossref(year=2012), "DETAILS_DIFFER"),
    (crossref(family="Nguyen"), "DETAILS_DIFFER"),
    (crossref(title="Deep sea sediment chemistry of the southern ocean"), "IDENTIFIER_POINTS_ELSEWHERE"),
])
def test_doi_is_compared_with_the_registered_work(reply, state):
    result, _ = check(REF, {"crossref": reply})
    assert result["state"] == state


def test_online_first_year_difference_of_one_is_accepted():
    assert check(REF, {"crossref": crossref(year=2020)})[0]["state"] == "MATCHED"


def test_unregistered_doi_needs_both_registries_to_say_so():
    assert check(REF, {"crossref": (404, None), "doi.org": (404, None)})[0]["state"] == "IDENTIFIER_NOT_REGISTERED"
    assert check(REF, {"crossref": (404, None), "doi.org": (200, {"responseCode": 100})})[0]["state"] == "IDENTIFIER_NOT_REGISTERED"
    assert check(REF, {"crossref": (404, None), "doi.org": (200, {"responseCode": 1})})[0]["state"] == "REGISTERED_ELSEWHERE"
    assert check(REF, {"crossref": (404, None)})[0]["state"] == "UNREACHABLE"


@pytest.mark.parametrize("status", [None, 429, 500, 403])
def test_failed_lookup_is_never_reported_as_a_fake_reference(status):
    result, _ = check(REF, {"crossref": (status, None)})
    assert result["state"] == "UNREACHABLE" and result["notice_check"] == "NOT_DONE"


def test_retraction_and_concern_notices_block():
    fetch = lambda url: crossref(**{"updated-by": [{"type": "retraction"}, {"type": "new_version"}]})
    report = M["check_all"]([M["parse_reference"](REF, "7")], fetch)
    assert report["references"][0]["notices"] == ["retraction"] and report["must_resolve"] == ["7"]
    fetch = lambda url: crossref(**{"updated-by": [{"type": "expression-of-concern"}]})
    assert M["check_all"]([M["parse_reference"](REF, "7")], fetch)["must_resolve"] == ["7"]
    fetch = lambda url: crossref(**{"updated-by": [{"type": "correction"}]})
    assert M["check_all"]([M["parse_reference"](REF, "7")], fetch)["must_resolve"] == []


def test_retracted_title_prefix_still_matches_the_reference():
    result, _ = check(REF, {"crossref": crossref(title="RETRACTED: " + TITLE)})
    assert result["state"] == "MATCHED" and result["notices"] == ["retraction"]


def pubmed(title=TITLE, pubtype=("Journal Article",)):
    return 200, {"result": {"12345": {"title": title, "pubdate": "2021 Mar", "authors": [{"name": "Tran A"}],
                                      "pubtype": list(pubtype), "articleids": []}}}


def test_pubmed_identity_and_retraction():
    text = f"Tran A. {TITLE}. 2021. PMID: 12345"
    assert check(text, {"eutils": pubmed()})[0]["state"] == "MATCHED"
    assert check(text, {"eutils": pubmed(pubtype=["Retracted Publication"])})[0]["notices"] == ["retraction"]
    missing = 200, {"result": {"12345": {"error": "cannot get document summary"}}}
    assert check(text, {"eutils": missing})[0]["state"] == "IDENTIFIER_NOT_REGISTERED"


def test_a_wrong_pmid_does_not_hide_behind_a_good_doi():
    result, _ = check(REF + " PMID: 12345", {"crossref": crossref(), "eutils": pubmed("Deep sea sediment chemistry of oceans")})
    assert result["state"] == "IDENTIFIER_POINTS_ELSEWHERE"


def test_vietnamese_reference_with_english_record_goes_to_a_person():
    text = "Trần A. Lượng muối ăn vào và tái phát đột quỵ. Tạp chí Thử nghiệm. 2021. doi:10.5555/abc.123"
    assert check(text, {"crossref": crossref()})[0]["state"] == "REVIEW"
    same = crossref(title="Lượng muối ăn vào và tái phát đột quỵ", family="Trần")
    assert check(text, {"crossref": same})[0]["state"] == "MATCHED"


def test_reference_without_identifier_is_sent_only_on_request():
    text = f"Tran A. {TITLE}. J Test Med. 2021."
    result, sent = check(text, {})
    assert result["state"] == "NO_IDENTIFIER" and sent == []
    hit = 200, {"message": {"items": [crossref()[1]["message"]]}}
    result, sent = check(text, {"crossref": hit}, search=True)
    assert result["state"] == "MATCHED" and "10.5555/abc.123" in result["detail"] and len(sent) == 1
    none = 200, {"message": {"items": [crossref("Another topic entirely about fish farms")[1]["message"]]}}
    assert check(text, {"crossref": none}, search=True)[0]["state"] == "NO_CONFIDENT_RECORD"


@pytest.mark.parametrize(("raw", "doi"), [
    ("10.1016/S0140-6736(20)30183-5.", "10.1016/s0140-6736(20)30183-5"),
    ("(10.5555/abc.123)", "10.5555/abc.123"), ("https://doi.org/10.5555/X;1,", "10.5555/x;1"),
])
def test_doi_punctuation(raw, doi):
    assert M["parse_reference"](raw, "1")["doi"] == doi


def test_word_file_reads_only_the_reference_list(tmp_path):
    document = Document()
    for line in ["Bàn luận bí mật chưa công bố doi:10.5555/prose", "TÀI LIỆU THAM KHẢO", REF, "PHỤ LỤC", "Bộ câu hỏi dài của nghiên cứu"]:
        document.add_paragraph(line)
    path = tmp_path / "bản thảo.docx"
    document.save(path)
    assert [r["doi"] for r in M["load_references"](path)] == ["10.5555/abc.123"]
    bare = Document()
    bare.add_paragraph("Bản thảo không có đề mục tài liệu, chỉ có văn xuôi")
    bare.save(path)
    with pytest.raises(ValueError, match="REFERENCE_HEADING_NOT_FOUND"):
        M["load_references"](path)


def test_csl_json_and_duplicates(tmp_path):
    item = {"id": "a", "title": TITLE, "DOI": "https://doi.org/10.5555/ABC.123", "author": [{"family": "Tran"}],
            "issued": {"date-parts": [[2021]]}}
    path = tmp_path / "refs.json"
    path.write_text(json.dumps([item, {**item, "id": "b"}]), encoding="utf-8")
    report = M["check_all"](M["load_references"](path), lambda url: crossref())
    assert M["check_all"](M["load_references"](path)[:1])["duplicates"] == {}
    assert report["states"] == {"MATCHED": 2} and report["duplicates"] == {"10.5555/abc.123": ["a", "b"]}


def test_command_line_is_offline_unless_asked(tmp_path):
    path = tmp_path / "refs.txt"
    path.write_text(REF, encoding="utf-8")
    done = subprocess.run([sys.executable, str(SCRIPT), str(path), "--json"], capture_output=True, text=True, encoding="utf-8")
    report = json.loads(done.stdout)
    assert done.returncode == 0 and report["mode"] == "offline" and report["states"] == {"NOT_CHECKED": 1}
    refused = subprocess.run([sys.executable, str(SCRIPT), str(path), "--search"], capture_output=True, text=True, encoding="utf-8")
    assert refused.returncode == 2
