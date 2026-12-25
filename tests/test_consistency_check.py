"""Arithmetic checks on printed results. All numbers below are invented."""

import json
from pathlib import Path
import runpy
import subprocess
import sys

from docx import Document
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/phan-tich-so-lieu/scripts/consistency_check.py"
M = runpy.run_path(str(SCRIPT))


def codes(findings):
    return [(f.status, f.code) for f in findings]


def table(rows, caption="", document_n=()):
    findings, checked, untestable = M["check_table"](rows, "bảng", caption, document_n)
    return codes(findings), checked, untestable


@pytest.mark.parametrize(("test", "stat", "dfs", "expected"), [
    ("z", 1.959964, (), 0.05), ("t", 2.228139, (10,), 0.05), ("t", 12.7062, (1,), 0.05),
    ("chi2", 3.841459, (1,), 0.05), ("chi2", 18.307, (10,), 0.05), ("F", 3.4928, (2, 20), 0.05),
    ("F", 4.9646, (1, 10), 0.05),
])
def test_p_values_match_published_critical_values(test, stat, dfs, expected):
    assert M["p_value"](test, stat, *dfs) == pytest.approx(expected, abs=2e-5)


@pytest.mark.parametrize("text", [
    "OR = 2,10 (KTC 95%: 1,30–3,39; p = 0,002)",
    "aOR 0.62 (95% CI 0.45 to 0.85, p=0.003)",
    "Có 45/120 (37,5%) người bệnh", "45/120 bệnh nhân, chiếm 37,5%",
    "t(28) = 2.05, p = 0.050", "z = 1,96, p < 0,05", "χ2(1) = 3,84, p = 0,05",
    "Giảm −1,9% (KTC 95% −3,6 đến −0,2)",
    "12/36 (33.3%)", "2/3 (66.6%)",  # truncation is a legitimate way to print
    "cỡ mẫu với Z = 1,96; p = 32,8%; d = 0,05",
    "p < 0,001", "tỷ lệ 12,5% (KTC 95%: 9,1–16,6)",
])
def test_consistent_text_raises_nothing(text):
    assert M["check_text"](text, "đoạn")[0] == []


@pytest.mark.parametrize(("text", "status", "code"), [
    ("OR = 2,10 (KTC 95%: 3,39–1,30)", "INCONSISTENT", "CI_REVERSED"),
    ("OR = 4,10 (KTC 95%: 1,30–3,39)", "INCONSISTENT", "ESTIMATE_OUTSIDE_CI"),
    ("OR 1.20 (95% CI -0.30 to 2.70)", "INCONSISTENT", "CI_OUT_OF_DOMAIN"),
    ("OR 1.71 (95% CI 0.74-3.95, p = 0.02)", "UNRESOLVED", "CI_P_DISAGREE"),
    ("OR = 2,10 (KTC 95%: 1,30–3,39; p = 0,04)", "UNRESOLVED", "P_NOT_FROM_CI"),
    ("Chênh 3,2% (KTC 95% -1,1 đến 7,5)", "UNRESOLVED", "CI_OUT_OF_DOMAIN"),
    ("Có 45/120 (35,7%) người bệnh", "INCONSISTENT", "PERCENT_MISMATCH"),
    ("t(28) = 2.05, p = 0.01", "INCONSISTENT", "P_MISMATCH"),
    ("t(28) = 2.05, p = 0.025", "UNRESOLVED", "P_ONE_SIDED"),
    ("p = 0,000", "UNRESOLVED", "P_ZERO"), ("p = 1,25", "INCONSISTENT", "P_OUT_OF_RANGE"),
])
def test_text_conflicts(text, status, code):
    assert codes(M["check_text"](text, "đoạn")[0]) == [(status, code)]


def test_multiplicity_adjusted_p_is_not_recomputed():
    assert M["check_text"]("Sau hiệu chỉnh Bonferroni, t(28) = 2.05, p = 0.15", "đoạn") == ([], 0)


def test_truncation_never_reaches_the_next_printed_value():
    assert M["percent_fits"](45, 120, "37,5") and not M["percent_fits"](45, 120, "37,4")


def test_grim():
    assert M["grim_possible"]("3.48", 25) and not M["grim_possible"]("3.47", 25)
    assert M["grim_possible"]("3.47", 25, items=4)  # 347/100
    assert M["grim_possible"]("5,19", 28) is False


HEAD = ["Đặc điểm", "Nhóm can thiệp (n = 50)", "Nhóm chứng (n = 40)"]


def test_table_uses_the_denominator_of_its_own_column():
    rows = [HEAD, ["Giới, n (%)", "", ""], ["Nam", "20 (40,0%)", "10 (25,0%)"], ["Nữ", "30 (60,0%)", "30 (75,0%)"]]
    assert table(rows) == ([], 4, 0)
    rows[2][1] = "20 (44,0%)"
    assert table(rows)[0] == [("INCONSISTENT", "PERCENT_MISMATCH")]


def test_percent_that_fits_only_another_column_is_not_a_clean_pass():
    rows = [HEAD, ["Nam", "20 (50,0%)", "10 (25,0%)"]]
    assert table(rows)[0] == [("UNRESOLVED", "OTHER_DENOMINATOR")]


def test_missing_data_denominator_is_a_question_not_an_error():
    rows = [HEAD, ["Hút thuốc", "12 (25,0%)", "10 (25,0%)"], ["(Thiếu)", "2", "0"]]
    assert table(rows)[0] == [("UNRESOLVED", "OTHER_DENOMINATOR")]


def test_undeclared_common_denominator_is_a_question():
    rows = [["Vị trí", "n (%) (N = 725)"], ["A", "121 (15,8%)"], ["B", "300 (39,2%)"]]
    assert table(rows)[0] == [("UNRESOLVED", "UNDECLARED_DENOMINATOR")]


def test_double_rounding_is_a_question():
    rows = [["Dấu hiệu", "n (%) (N = 215)"], ["A", "29 (14%)"]]
    assert table(rows)[0] == [("UNRESOLVED", "ROUNDING")]


def test_header_count_followed_by_percentage_is_not_one_number():
    rows = [["Dấu hiệu", "N = 725 100%"], ["A n (%)", "145 (20,0%)"]]
    assert table(rows) == ([], 1, 0)


def test_separate_count_and_percentage_columns():
    rows = [["Biến", "Nhóm", "Frequency (N = 356)", "Percentage"], ["Giới", "Nam", "172", "40,22"], ["", "Nữ", "184", "51,69"]]
    assert table(rows)[0] == [("INCONSISTENT", "PERCENT_MISMATCH")]
    rows[1][3] = "48,31"
    assert table(rows) == ([], 2, 0)


def test_two_sample_sizes_in_a_caption_do_not_choose_a_denominator():
    rows = [["Biến", "Nhóm", "n", "%"], ["Giới", "Nam", "30", "30,0"], ["", "Nữ", "70", "70,0"],
            ["Tuổi", "<40", "45", "50,0"], ["", "≥40", "45", "50,0"]]
    assert table(rows, "khảo sát (n = 110) và phỏng vấn (n = 25)") == ([], 4, 0)


def test_percentages_across_rows():
    rows = [["Biến", "Có", "Không"], ["Giới, n (%)", "", ""], ["Nam", "30 (60,0%)", "20 (40,0%)"],
            ["Nữ", "10 (25,0%)", "30 (75,0%)"], ["<40", "12 (40,0%)", "18 (60,0%)"], ["≥40", "28 (46,7%)", "32 (53,3%)"]]
    assert table(rows) == ([], 8, 0)
    rows[3][1] = "10 (52,0%)"
    assert table(rows)[0] == [("INCONSISTENT", "PERCENT_MISMATCH")]


def test_table_without_any_denominator_is_reported_untestable():
    assert table([["Biến", "n (%)"], ["Nam", "20 (40,0%)"]]) == ([], 0, 1)


def test_mean_sd_cells_are_not_read_as_percentages():
    assert table([HEAD, ["Tuổi, trung bình (SD)", "52 (10)", "51 (9)"]]) == ([], 0, 0)


def _docx(path, cell="20 (40,0%)"):
    document = Document()
    document.add_paragraph("Bảng 1. Đặc điểm (n = 50)")
    grid = document.add_table(rows=3, cols=3)
    for i, row in enumerate([["Biến", "Nhóm", "n (%)"], ["Giới", "Nam", cell], ["", "Nữ", "30 (60,0%)"]]):
        for j, value in enumerate(row):
            grid.cell(i, j).text = value
    grid.cell(1, 0).merge(grid.cell(2, 0))
    document.save(path)
    return path


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")


def test_word_file_with_merged_cells_and_exit_codes(tmp_path):
    good = run("document", _docx(tmp_path / "tốt.docx"), "--json")
    assert good.returncode == 0, good.stderr
    assert json.loads(good.stdout)["checked"] == 2
    bad = run("document", _docx(tmp_path / "sai.docx", "20 (44,0%)"), "--json")
    assert bad.returncode == 1
    assert json.loads(bad.stdout)["findings"][0]["code"] == "PERCENT_MISMATCH"


def test_nothing_testable_is_never_reported_as_a_pass(tmp_path):
    path = tmp_path / "a.txt"
    path.write_text("Không có số nào kiểm được.", encoding="utf-8")
    assert "NOTHING_TESTABLE" in run("document", path).stdout
