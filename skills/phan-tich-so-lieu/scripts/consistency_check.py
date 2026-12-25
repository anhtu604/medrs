"""Recompute what a manuscript's own printed numbers allow (stdlib only, offline).

Reads .docx, .md or .txt; accepts Vietnamese (12,5%; KTC 95%) and English notation.

Design rules:
* a printed number is an interval: every value that rounding OR truncation prints that way;
* INCONSISTENT only when no tried reading fits; a mismatch another reading could
  explain is UNRESOLVED; what cannot be tested is not counted as passed.
These are necessary conditions. A clean run does not show that the numbers are right.
"""

import argparse
import json
from dataclasses import asdict, dataclass
from fractions import Fraction
from math import ceil, erfc, exp, floor, inf, isfinite, lgamma, log, sqrt
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUM = r"[-−]?(?:\d+(?:[.,]\d+)?|[.,]\d+)"
# "N = 725 100%" is a count then a percentage, not 725100.
COUNT = r"(?:\d{1,3}(?:[.,\s]\d{3})+(?!\s*%|\d)|\d+)"


@dataclass
class Finding:
    status: str  # INCONSISTENT | UNRESOLVED
    code: str
    location: str
    excerpt: str
    message: str


# ---------- printed numbers ----------

def _decimal(text):
    return text.strip().replace("−", "-").replace(",", ".")


def printed_interval(text):
    """Range of true values that rounding or truncation prints as `text`; a positive upper end is excluded."""
    clean = _decimal(text)
    value = Fraction(clean)
    unit = Fraction(1, 10 ** len(clean.partition(".")[2]))
    if value > 0:
        return value - unit / 2, value + unit
    if value < 0:
        return value - unit, value + unit / 2
    return -unit, unit


def parse_count(text):
    return int(re.sub(r"[.,\s]", "", text))


def percent_fits(count, denominator, percent):
    if denominator <= 0 or count > denominator:
        return False
    low, high = printed_interval(percent)
    return low <= Fraction(100 * count, denominator) < high


def shared_denominator(pairs):
    """One integer that explains two or more different (count, percent) pairs, or None."""
    low, high = 1, None
    for count, percent in pairs:
        least, most = printed_interval(percent)
        if count <= 0 or least <= 0:
            continue
        low = max(low, count, floor(100 * count / most) + 1)
        top = floor(100 * count / least)
        high = top if high is None else min(high, top)
    if len({k for k, _ in pairs if k > 0}) < 2 or high is None or low > high:
        return None
    return low


def grim_possible(mean, n, items=1):
    """GRIM: can `n` integer scores (averaged over `items`) give this printed mean?"""
    low, high = printed_interval(mean)
    return ceil(low * n * items) < high * n * items


# ---------- distributions (upper tails) ----------

def _gamma_q(a, x):
    """Regularized upper incomplete gamma."""
    if x <= 0:
        return 1.0
    scale = exp(-x + a * log(x) - lgamma(a))
    if x < a + 1:
        term = total = 1 / a
        k = a
        while abs(term) > abs(total) * 1e-15:
            k += 1
            term *= x / k
            total += term
        return max(0.0, 1 - total * scale)
    b, c = x + 1 - a, 1e300
    d = h = 1 / b
    for i in range(1, 10000):
        an = -i * (i - a)
        b += 2
        d = 1 / ((an * d + b) or 1e-300)
        c = (b + an / c) or 1e-300
        h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
    return h * scale


def _beta_i(a, b, x):
    """Regularized incomplete beta (Lentz continued fraction)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    if x > (a + 1) / (a + b + 2):
        return 1 - _beta_i(b, a, 1 - x)
    front = exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * log(x) + b * log(1 - x)) / a
    c, d = 1.0, 1 / ((1 - (a + b) * x / (a + 1)) or 1e-300)
    h = d
    for m in range(1, 10000):
        for an in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                   -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 / ((1 + an * d) or 1e-300)
            c = (1 + an / c) or 1e-300
            h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
    return front * h


def p_value(test, statistic, df1=None, df2=None):
    """Two-sided p for z/t; upper-tail p for chi2/F."""
    s = abs(float(statistic))
    if test == "z":
        return erfc(s / sqrt(2))
    if test == "t":
        return _beta_i(df1 / 2, 0.5, df1 / (df1 + s * s))
    if test == "chi2":
        return _gamma_q(df1 / 2, s / 2)
    if test == "F":
        return _beta_i(df2 / 2, df1 / 2, df2 / (df2 + df1 * s))
    raise ValueError("UNKNOWN_TEST:" + test)


def _p_agrees(low, high, operator, printed):
    """Could a true p in [low, high] be reported as `operator printed`?"""
    p_low, p_high = map(float, printed_interval(printed))
    bound = float(Fraction(_decimal(printed)))
    if operator in "<≤":
        return low <= bound
    if operator in ">≥":
        return high >= bound
    return low <= p_high and high >= p_low


# ---------- running text ----------

P_CLAUSE = rf"\bp(?:[-\s]?(?:value|trị))?\s*(?P<op>[=<>≤≥])\s*(?P<p>{NUM})"
RATIO = (r"(?:a|c)?(?:OR|RR|HR|PR|IRR|SHR)(?:\s*(?:hiệu chỉnh|thô|hc))?|(?:adjusted\s+|crude\s+)?"
         r"(?:odds|risk|hazard|prevalence|rate) ratio|tỷ số (?:chênh|nguy cơ|số chênh|tỷ lệ hiện mắc)")
CI_LABEL = r"(?:(?:KTC|CI|khoảng tin cậy|confidence interval)\s*(?P<l1>9\d(?:[.,]\d)?)\s*%|(?P<l2>9\d(?:[.,]\d)?)\s*%\s*(?:KTC|CI|khoảng tin cậy|confidence interval))"
CI = rf"{CI_LABEL}\s*[:=,]?\s*[(\[]?\s*(?P<lo>{NUM})\s*%?\s*(?:–|—|-|;|,\s|to\b|đến\b)\s*(?P<hi>{NUM})"
TAIL = rf"(?:\s*%?\s*[)\]]?\s*[;,]?\s*(?:với\s+)?{P_CLAUSE})?"
RATIO_CI = re.compile(rf"(?<!\w)(?i:{RATIO})\)?\s*(?:[=:,]|là|of|was)?\s*(?P<est>{NUM})\s*[;,(\[]*\s*(?i:{CI}{TAIL})")
PERCENT_CI = re.compile(rf"(?P<est>{NUM})\s*%\s*[;,(\[]*\s*(?i:{CI})")
MEAN_CI = re.compile(rf"(?P<est>{NUM})\s*(?:±\s*{NUM}|\(\s*{NUM}\s*\))\s*[;,(\[]*\s*(?i:{CI})")
FRACTION = re.compile(
    rf"(?<![\d.,/])(?P<k>{COUNT})\s*/\s*(?P<n>{COUNT})(?![\d/])[^\d.;()]{{0,40}}[(,:]?\s*(?:chiếm\s*)?(?P<p>\d+(?:[.,]\d+)?)\s*%")
TEST = re.compile(
    rf"(?<![\w])(?:(?P<t>t)\s*\(\s*(?P<tdf>{NUM})\s*\)|(?P<f>F)\s*\(\s*(?P<d1>{NUM})\s*[,;]\s*(?P<d2>{NUM})\s*\)"
    rf"|(?P<c>χ2|χ²|chi2|X2|X²)\s*\(\s*(?P<cdf>\d+)\s*(?:[,;]\s*[nN]\s*=\s*{COUNT}\s*)?\)|(?P<z>[zZ]))"
    rf"\s*=\s*(?P<s>{NUM})\s*[,;]\s*(?i:{P_CLAUSE})(?!\d|[.,]\d|\s*%)")
P_ZERO = re.compile(r"\bp\s*=\s*0[.,]0+(?!\d)", re.IGNORECASE)
P_RANGE = re.compile(rf"\bp\s*[=>]\s*(?P<p>[1-9]\d*[.,]\d+)(?!\d|\s*%)", re.IGNORECASE)
ADJUSTED_P = re.compile(r"bonferroni|holm|tukey|fdr|benjamini|hiệu chỉnh p|p hiệu chỉnh|adjusted p|one-(?:tailed|sided)|một phía",
                        re.IGNORECASE)


def _ci_findings(match, kind, location):
    text = match.group(0).strip()
    low, high, est = (printed_interval(match[g]) for g in ("lo", "hi", "est"))

    def add(status, code, message):
        return Finding(status, code, location, text, message)

    if low[0] > high[1]:
        return [add("INCONSISTENT", "CI_REVERSED", "Cận dưới lớn hơn cận trên")]
    found = []
    if est[1] < low[0] or est[0] > high[1]:
        found.append(add("INCONSISTENT", "ESTIMATE_OUTSIDE_CI", "Ước lượng nằm ngoài khoảng tin cậy của chính nó"))
    # A negative estimate is a change or difference, not a proportion.
    if kind == "percent" and est[1] >= 0 and (low[1] < 0 or high[0] > 100):
        found.append(add("UNRESOLVED", "CI_OUT_OF_DOMAIN",
                         "Khoảng tin cậy ra ngoài 0–100%: hợp lệ nếu là hiệu hay mức thay đổi, sai nếu là tỷ lệ"))
    if kind == "ratio" and low[1] < 0:
        found.append(add("INCONSISTENT", "CI_OUT_OF_DOMAIN", "Khoảng tin cậy của tỷ số không thể âm"))
    if found:
        return found
    if kind == "mean" and not (low[0] + high[0] <= 2 * est[1] and low[1] + high[1] >= 2 * est[0]):
        return [add("UNRESOLVED", "MEAN_CI_ASYMMETRIC",
                    "Số trung bình không nằm giữa khoảng tin cậy; chỉ hợp lý nếu dùng bootstrap, biến đổi hoặc mô hình")]
    if kind != "ratio" or not match["p"]:
        return []
    alpha = 1 - float(_decimal(match["l1"] or match["l2"])) / 100
    p_low, p_high = map(float, printed_interval(match["p"]))
    significant = match["op"] in "<≤" and float(_decimal(match["p"])) <= alpha or match["op"] == "=" and p_high < alpha
    not_significant = match["op"] in ">≥" and p_low >= alpha * .9 or match["op"] == "=" and p_low >= alpha
    if (low[0] > 1 or high[1] < 1) and not_significant or low[1] < 1 < high[0] and significant:
        return [add("UNRESOLVED", "CI_P_DISAGREE",
                    "Khoảng tin cậy và p cho kết luận ngược nhau; kiểm xem hai số có cùng một kiểm định không")]
    if low[0] <= 0 or est[0] <= 0:
        return []
    # Wald on the log scale: SE from the CI width, z from the estimate.
    lo, hi, es = ([log(float(v)) for v in pair] for pair in (low, high, est))
    # A Wald interval is symmetric in logs; otherwise another method was used and p is not recomputed.
    if lo[0] + hi[0] > 2 * es[1] or lo[1] + hi[1] < 2 * es[0]:
        return []
    quantile = _normal_quantile(1 - alpha / 2)
    widest, narrowest = (hi[1] - lo[0]) / 2 / quantile, max((hi[0] - lo[1]) / 2 / quantile, 0)
    nearest = 0 if es[0] <= 0 <= es[1] else min(abs(es[0]), abs(es[1]))
    farthest = max(abs(es[0]), abs(es[1]))
    p_from, p_to = (0.0 if narrowest == 0 else p_value("z", farthest / narrowest)), p_value("z", nearest / widest)
    if not _p_agrees(p_from, p_to, match["op"], match["p"]):
        return [add("UNRESOLVED", "P_NOT_FROM_CI",
                    f"p tính lại từ khoảng tin cậy (Wald) nằm trong {p_from:.2g}–{p_to:.2g}, khác p đã ghi")]
    return []


def _normal_quantile(q):
    low, high = 0.0, 10.0
    for _ in range(80):
        middle = (low + high) / 2
        low, high = (middle, high) if 1 - erfc(middle / sqrt(2)) / 2 < q else (low, middle)
    return low


def _test_finding(match, location):
    if match["t"]:
        test, dfs = "t", [match["tdf"]]
    elif match["f"]:
        test, dfs = "F", [match["d1"], match["d2"]]
    elif match["c"]:
        test, dfs = "chi2", [match["cdf"]]
    else:
        test, dfs = "z", []
    dfs = [float(_decimal(v)) for v in dfs]
    if any(v <= 0 for v in dfs):
        return None
    low, high = (abs(float(v)) for v in printed_interval(match["s"]))
    low, high = min(low, high), max(low, high)
    p_from, p_to = p_value(test, high, *dfs), p_value(test, low, *dfs)
    if _p_agrees(p_from, p_to, match["op"], match["p"]):
        return None
    if test in "tz" and _p_agrees(p_from / 2, p_to / 2, match["op"], match["p"]):
        return Finding("UNRESOLVED", "P_ONE_SIDED", location, match.group(0), "p chỉ khớp nếu kiểm định một phía; bản thảo chưa nêu")
    return Finding("INCONSISTENT", "P_MISMATCH", location, match.group(0),
                   f"p tính lại từ thống kê kiểm định nằm trong {p_from:.2g}–{p_to:.2g}")


def check_text(text, location):
    """Return (findings, number of checks performed) for one paragraph or cell."""
    findings, checked = [], 0
    ratio_spans = []
    for pattern, kind in ((RATIO_CI, "ratio"), (PERCENT_CI, "percent"), (MEAN_CI, "mean")):
        for match in pattern.finditer(text):
            if kind != "ratio" and any(a <= match.start() < b for a, b in ratio_spans):
                continue
            if kind == "ratio":
                ratio_spans.append(match.span())
            checked += 1
            findings += _ci_findings(match, kind, location)
    for match in FRACTION.finditer(text):
        k, n = parse_count(match["k"]), parse_count(match["n"])
        if n == 0:
            continue
        checked += 1
        if not percent_fits(k, n, match["p"]):
            findings.append(Finding("INCONSISTENT", "PERCENT_MISMATCH", location, match.group(0),
                                    f"{k}/{n} = {100 * k / n:.2f}%"))
    for match in TEST.finditer(text):
        sentence = re.split(r"[.!?]\s", text[:match.start()])[-1] + re.split(r"[.!?]\s", text[match.start():])[0]
        if ADJUSTED_P.search(sentence):
            continue
        checked += 1
        finding = _test_finding(match, location)
        if finding:
            findings.append(finding)
    for match in P_ZERO.finditer(text):
        findings.append(Finding("UNRESOLVED", "P_ZERO", location, match.group(0), "p không bằng 0; ghi dạng p < 0,001"))
    for match in P_RANGE.finditer(text):
        findings.append(Finding("INCONSISTENT", "P_OUT_OF_RANGE", location, match.group(0), "p lớn hơn 1"))
    return findings, checked


# ---------- tables ----------

N_HEADER = re.compile(rf"\b[nN]\s*[=:]\s*(?P<n>{COUNT})")
CELL = re.compile(rf"^\s*(?P<k>{COUNT})\s*\(\s*(?P<p>\d+(?:[.,]\d+)?)\s*(?P<pct>%?)\s*\)\s*[*†‡§a-e]*\s*$")
NOT_PERCENT = re.compile(r"±|\bSD\b|\bIQR\b|\bTB\b|\bĐLC\b|mean|median|trung (?:bình|vị)|tứ phân vị", re.IGNORECASE)
COUNT_COLUMN = re.compile(r"^(?:n|sl|số lượng|tần số|số ca|số (?:người )?bệnh(?: nhân)?|frequency|count|no\.?)(?:\s*[(,]?\s*n\s*=[^)]*\)?)?$", re.IGNORECASE)
PERCENT_COLUMN = re.compile(r"^(?:%|tỷ lệ(?:\s*\(?%\)?)?|tỉ lệ(?:\s*\(?%\)?)?|percent(?:age)?|n?\s*\(?%\)?)$", re.IGNORECASE)
MISSING_ROW = re.compile(r"\(?(?:missing|unknown|thiếu|khuyết|không rõ|không có thông tin)\b", re.IGNORECASE)
TOTAL_ROW = re.compile(r"^(?:tổng(?: số| cộng)?|total|cộng|chung)\b", re.IGNORECASE)


def _cells(rows):
    """Yield (row, column, count, percent, header text) for 'k (p%)' cells and 'n | %' column pairs."""
    header_rows = 0
    while header_rows < len(rows) and not any(
            CELL.match(c) or re.fullmatch(rf"\s*{COUNT}\s*", c) for c in rows[header_rows][1:]):
        header_rows += 1
        if header_rows == 4:
            break
    headers = rows[:header_rows]

    def header(column):
        return [row[column].strip() for row in headers if column < len(row)]

    # A variable name directly under the header has no counts, so it was read as a header row.
    section = rows[header_rows - 1][0] if header_rows > 1 else ""
    for r in range(header_rows, len(rows)):
        row = rows[r]
        label = row[0] if row else ""
        if not (len(row) > 1 and re.search(r"\d", row[1])):  # a p-value may sit further right
            section = label
        context = section + " " + label
        for c in range(1, len(row)):
            own = header(c)
            match = CELL.match(row[c])
            if match and not NOT_PERCENT.search(label) and not (NOT_PERCENT.search(section) and "%" not in label):
                if match["pct"] or "%" in context + " ".join(own):
                    yield r, c, parse_count(match["k"]), match["p"], " ".join(own), _row_n(row, headers)
            elif (c + 1 < len(row) and own and COUNT_COLUMN.match(own[-1]) and header(c + 1)
                  and PERCENT_COLUMN.match(header(c + 1)[-1]) and re.fullmatch(rf"\s*{COUNT}\s*", row[c])):
                percent = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*%?\s*", row[c + 1])
                if percent:
                    yield r, c, parse_count(row[c]), percent[1], " ".join(own + header(c + 1)), None


def _row_n(row, headers):
    """The row's own N, printed in a column headed just 'n'."""
    for c in range(1, len(row)):
        names = [h[c].strip() for h in headers if c < len(h) and h[c].strip()]
        if names and COUNT_COLUMN.match(names[-1]) and re.fullmatch(rf"\s*{COUNT}\s*", row[c]):
            return parse_count(row[c])
    return None


def _blocks(rows, cells):
    """Map each counting row to the rows of the same variable (its categories)."""
    counting = sorted({r for r, *_ in cells if not TOTAL_ROW.match(rows[r][0].strip())})
    names = {r: rows[r][0].strip() for r in counting}
    # Two label columns: the variable name appears once (blank or merged below it).
    paired = any(b == a + 1 and names[b] in ("", names[a]) for a, b in zip(counting, counting[1:]))
    blocks, current = {}, []
    for r in counting:
        new_variable = paired and names[r] and (not current or names[r] != names[current[-1]])
        if not current or r != current[-1] + 1 or new_variable:
            current = []
        current.append(r)
        blocks[r] = current
    return blocks


def check_table(rows, location, caption="", document_n=()):
    """Compare counts with percentages, trying every denominator the manuscript itself offers."""
    cells = list(_cells(rows))
    if not cells:
        return [], 0, 0
    blocks = _blocks(rows, cells)
    counts = {(r, c): k for r, c, k, *_ in cells}
    totals = {c: k for (r, c), k in counts.items() if TOTAL_ROW.match(rows[r][0].strip())}
    all_n = {parse_count(m["n"]) for row in rows[:4] for cell in row for m in N_HEADER.finditer(cell)}
    caption_n = {parse_count(m["n"]) for m in N_HEADER.finditer(caption)}
    across = {r: sum(v for (x, _), v in counts.items() if x == r) for r, *_ in cells}
    by_row = [percent_fits(k, across[r], percent) for r, _, k, percent, *_ in cells if across[r] != k]
    row_percent = len(by_row) >= 4 and sum(by_row) >= .8 * len(by_row)  # the table prints percentages across rows
    findings, checked, untestable, other, failed, mismatches = [], 0, 0, {}, {}, []
    for r, c, k, percent, head, row_n in cells:
        own = N_HEADER.search(head)
        block = sum(counts.get((x, c), 0) for x in blocks.get(r, []))
        # A caption naming two sample sizes does not say which column each belongs to.
        primary = (parse_count(own["n"]) if own else row_n or totals.get(c)
                   or (next(iter(caption_n)) if len(caption_n) == 1 else None))
        if row_percent and not (primary and percent_fits(k, primary, percent)):
            primary = across[r]
        if primary is None and percent_fits(k, block, percent):
            primary = block
        if primary is None and not all_n and not caption_n:
            untestable += 1
            continue
        checked += 1
        if primary and percent_fits(k, primary, percent):
            continue
        failed.setdefault(c, []).append((k, percent))
        missing = next((parse_count(rows[x][c]) for x in range(r + 1, min(r + 9, len(rows)))
                        if c < len(rows[x]) and MISSING_ROW.match(" ".join(rows[x][:2]).strip())
                        and re.fullmatch(rf"\s*{COUNT}\s*", rows[x][c])), 0)
        readings = [("n riêng của hàng", [row_n or 0]),
                    ("tổng các nhóm của biến (có thể thiếu số liệu)", [block]),
                    ("n trừ số thiếu", [(primary or 0) - missing]),
                    ("tổng theo hàng (tỷ lệ % theo hàng)", [across[r]]),
                    ("dòng Tổng", [totals.get(c, 0)]),
                    ("n ghi ở chỗ khác của bảng", all_n | caption_n),
                    ("n ghi ở chỗ khác của bản thảo", document_n)]
        excerpt = f"{rows[r][0].strip() or rows[r][1].strip()}: {k} ({percent}%)"
        reading = next((name for name, ns in readings if any(n != primary and percent_fits(k, n, percent) for n in ns)), None)
        unit = Fraction(1, 10 ** len(_decimal(percent).partition(".")[2]))
        if reading:
            other.setdefault((f"chỉ khớp với {reading}; cần ghi rõ mẫu số", "OTHER_DENOMINATOR"), []).append(excerpt)
        elif primary and k <= primary and abs(Fraction(100 * k, primary) - Fraction(_decimal(percent))) <= unit:
            other.setdefault(("lệch một đơn vị ở chữ số cuối; có thể do làm tròn hai lần", "ROUNDING"), []).append(excerpt)
        elif primary:
            mismatches.append((r, c, k, primary, excerpt))
        else:
            checked -= 1
            untestable += 1
    for r, c, k, primary, excerpt in mismatches:
        implied = shared_denominator(failed[c])
        if implied:
            message = f"cột {c + 1} khớp với một mẫu số không ghi trong bản thảo (khoảng {implied}); cần ghi rõ mẫu số"
            other.setdefault((message, "UNDECLARED_DENOMINATOR"), []).append(excerpt)
        else:
            findings.append(Finding("INCONSISTENT", "PERCENT_MISMATCH", f"{location}, hàng {r + 1}, cột {c + 1}", excerpt,
                                    f"{k}/{primary} = {100 * k / primary:.2f}%; không mẫu số nào trong bản thảo cho ra tỷ lệ này"))
    for (message, code), examples in other.items():
        findings.append(Finding("UNRESOLVED", code, location, "; ".join(examples[:3]), f"{len(examples)} ô {message}"))
    return findings, checked, untestable


# ---------- documents ----------

def _paragraph_text(paragraph):
    parts = []
    for node in paragraph.iter():
        if node.tag == W + "t":
            parts.append(node.text or "")
        elif node.tag in (W + "tab", W + "br"):
            parts.append(" ")
        elif node.tag == W + "noBreakHyphen":
            parts.append("-")
    return "".join(parts)


def _docx_blocks(path):
    with ZipFile(path) as archive:
        body = ET.fromstring(archive.read("word/document.xml")).find(W + "body")

    def walk(parent):
        for node in parent:
            if node.tag == W + "p":
                yield "text", _paragraph_text(node)
            elif node.tag == W + "tbl":
                rows = []
                for tr in node.findall(W + "tr"):
                    row = []
                    for tc in tr.findall(W + "tc"):
                        text = " ".join(_paragraph_text(p) for p in tc.iter(W + "p")).strip()
                        span = tc.find(f"{W}tcPr/{W}gridSpan")
                        merge = tc.find(f"{W}tcPr/{W}vMerge")
                        if merge is not None and merge.get(W + "val") != "restart" and rows and len(row) < len(rows[-1]):
                            text = rows[-1][len(row)]
                        row += [text] * (int(span.get(W + "val")) if span is not None else 1)
                    rows.append(row)
                yield "table", rows
            elif node.tag == W + "sdt" and node.find(W + "sdtContent") is not None:
                yield from walk(node.find(W + "sdtContent"))

    yield from walk(body)


def _text_blocks(path):
    table = []
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines() + [""]:
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            if not re.fullmatch(r"[|\s:-]+", stripped):
                table.append([c.strip() for c in stripped[1:-1].split("|")])
            continue
        if "\t" in line:
            table.append([c.strip() for c in line.split("\t")])
            continue
        if table:
            yield "table", table
            table = []
        if stripped:
            yield "text", stripped


def check_document(path):
    path = Path(path)
    blocks = list(_docx_blocks(path) if path.suffix.lower() == ".docx" else _text_blocks(path))
    document_n = {parse_count(m["n"]) for kind, content in blocks
                  for text in ([content] if kind == "text" else [cell for row in content for cell in row])
                  for m in N_HEADER.finditer(text)}
    findings, checked, untestable, paragraphs, tables = [], 0, 0, 0, 0
    caption = ""
    for kind, content in blocks:
        if kind == "text":
            paragraphs += 1
            if content.strip():
                caption = content if re.match(r"\s*(?:bảng|table)\b", content, re.IGNORECASE) else ""
            found, count = check_text(content, f"đoạn {paragraphs}")
        else:
            tables += 1
            found, count, skipped = check_table(content, f"bảng thứ {tables}", caption, document_n)
            caption = ""
            untestable += skipped
            for r, row in enumerate(content):
                for c, cell in enumerate(row):
                    if c and row[c - 1] == cell:
                        continue  # merged cell repeated across the grid
                    extra, n = check_text(cell, f"bảng thứ {tables}, hàng {r + 1}, cột {c + 1}")
                    found, count = found + extra, count + n
        findings += found
        checked += count
    inconsistent = sum(f.status == "INCONSISTENT" for f in findings)
    status = ("INCONSISTENT" if inconsistent else "NOTHING_TESTABLE" if not checked and not findings
              else "REVIEW" if findings else "NO_CONFLICT_FOUND")
    return {"status": status, "checked": checked, "untestable_cells": untestable,
            "inconsistent": inconsistent, "unresolved": len(findings) - inconsistent,
            "findings": [asdict(f) for f in findings],
            "scope": "Kiểm số học trên số đã in; không chứng minh số liệu đúng, không thay đối chiếu với output gốc. "
                     "Không đọc hình, chú thích cuối trang và bảng dạng ảnh."}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    document = commands.add_parser("document", help="kiểm một bản thảo .docx/.md/.txt")
    document.add_argument("path", type=Path)
    document.add_argument("--json", action="store_true")
    grim = commands.add_parser("grim", help="số trung bình của điểm nguyên có khả thi với n không")
    grim.add_argument("mean")
    grim.add_argument("n", type=int)
    grim.add_argument("--items", type=int, default=1)
    args = parser.parse_args(argv)
    if args.command == "grim":
        possible = grim_possible(args.mean, args.n, args.items)
        print("POSSIBLE" if possible else "INCONSISTENT")
        return 0 if possible else 1
    report = check_document(args.path)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"{report['status']}: {report['checked']} phép kiểm, {report['inconsistent']} mâu thuẫn, "
              f"{report['unresolved']} cần xem, {report['untestable_cells']} ô không đủ mẫu số")
        for f in report["findings"]:
            print(f"[{f['status']}] {f['code']} | {f['location']} | {f['excerpt']}\n    {f['message']}")
        print(report["scope"])
    return 1 if report["inconsistent"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
