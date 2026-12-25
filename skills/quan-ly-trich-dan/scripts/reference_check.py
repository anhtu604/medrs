"""Check that listed references exist and that each DOI/PMID belongs to the cited work.

Input: .docx/.txt/.md reference list (one reference per paragraph/line) or CSL-JSON.
Without --online nothing leaves the machine: only identifiers are extracted.
With --online the DOI/PMID goes to Crossref, doi.org or NCBI; a reference that has no
identifier is sent as its bibliographic text, only when --search is also given.
Never pass manuscript prose. No contact e-mail or user detail is sent.

A match proves identity only, not that the source supports the sentence citing it.
No record is not proof of fabrication: many Vietnamese journals, theses and
regulations are in neither registry.
"""

import argparse
import json
from pathlib import Path
import re
import sys
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from zipfile import ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DOI = re.compile(r"\b10\.\d{4,9}/[^\s\"<>]+", re.IGNORECASE)
PMID = re.compile(r"\bPMID\s*:?\s*(\d{1,8})\b|pubmed\.ncbi\.nlm\.nih\.gov/(\d{1,8})", re.IGNORECASE)
HEADING = re.compile(r"^\s*(?:[IVX\d.]+\s*)?(?:tài liệu tham khảo|danh mục tài liệu tham khảo|references|bibliography)\s*:?\s*$",
                     re.IGNORECASE)
AFTER = re.compile(r"^\s*(?:phụ lục|appendix|appendices)\b", re.IGNORECASE)
VIETNAMESE = re.compile(r"[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.IGNORECASE)
NOTICES = {"retraction", "partial_retraction", "withdrawal", "removal", "expression_of_concern",
           "correction", "corrigendum", "erratum"}
SERIOUS = {"retraction", "partial_retraction", "withdrawal", "removal", "expression_of_concern"}


def _tokens(text):
    text = re.sub(r"<[^>]+>", " ", str(text or "")).casefold().replace("đ", "d")
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", text)


def title_overlap(registered_title, reference_text):
    """Share of the registered title's words that occur, in order, in the reference."""
    title, words = _tokens(registered_title), _tokens(reference_text)
    if not title:
        return 0.0
    # Longest common subsequence keeps word order, so shared topic words alone do not match.
    previous = [0] * (len(words) + 1)
    for a in title:
        current = [0]
        for j, b in enumerate(words, 1):
            current.append(previous[j - 1] + 1 if a == b else max(previous[j], current[-1]))
        previous = current
    return previous[-1] / len(title)


def clean_doi(raw):
    doi = raw.rstrip(".,;:'’”")
    while doi.endswith((")", "]")) and doi.count(doi[-1]) > doi.count({")": "(", "]": "["}[doi[-1]]):
        doi = doi[:-1].rstrip(".,;:")
    return doi.casefold()


def parse_reference(text, identifier):
    doi, pmid = DOI.search(text), PMID.search(text)
    return {"id": identifier, "text": text.strip(), "doi": clean_doi(doi[0]) if doi else None,
            "pmid": (pmid[1] or pmid[2]) if pmid else None}


def _lines(path):
    if path.suffix.lower() != ".docx":
        return path.read_text(encoding="utf-8-sig").splitlines()
    with ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    return ["".join(t.text or "" for t in p.iter(W + "t")) for p in root.iter(W + "p")]


def load_references(path):
    path = Path(path)
    if path.suffix.lower() == ".json":
        items = json.loads(path.read_text(encoding="utf-8-sig"))
        references = []
        for i, item in enumerate(items, 1):
            names = " ".join(a.get("family") or a.get("literal") or "" for a in item.get("author", []))
            parts = (item.get("issued") or {}).get("date-parts") or [[""]]
            row = parse_reference(f"{names}. {item.get('title', '')}. {parts[0][0] if parts[0] else ''}", str(item.get("id", i)))
            row["doi"] = clean_doi(re.sub(r"^https?://(?:dx\.)?doi\.org/", "", item["DOI"])) if item.get("DOI") else None
            row["pmid"] = str(item["PMID"]) if item.get("PMID") else None
            references.append(row)
        return references
    lines = _lines(path)
    headings = [i for i, line in enumerate(lines) if HEADING.match(line)]
    if headings:
        lines = lines[headings[-1] + 1:]
        lines = lines[:next((i for i, line in enumerate(lines) if AFTER.match(line)), len(lines))]
    elif path.suffix.lower() == ".docx":
        raise ValueError("REFERENCE_HEADING_NOT_FOUND")  # never treat manuscript prose as references
    return [parse_reference(line, str(i)) for i, line in
            enumerate((line for line in lines if len(_tokens(line)) >= 4), 1)]


# ---------- registries ----------

def http_json(url):
    """Return (HTTP status or None when unreachable, parsed JSON)."""
    time.sleep(0.4)  # below NCBI's limit of 3 requests per second without a key
    try:
        with urlopen(Request(url, headers={"User-Agent": "reference-check/1.0", "Accept": "application/json"}), timeout=20) as reply:
            return reply.status, json.loads(reply.read(8_000_000))
    except HTTPError as error:
        return error.code, None
    except (URLError, TimeoutError, OSError, ValueError):
        return None, None


def _crossref_record(message):
    title = " ".join(message.get("title") or [])
    subtitle = " ".join(message.get("subtitle") or [])
    parts = (message.get("issued") or {}).get("date-parts") or [[None]]
    notices = sorted({str(u.get("type", "")).casefold().replace(" ", "_").replace("-", "_")
                      for u in message.get("updated-by") or []} & NOTICES)
    if re.match(r"\W*(?:retracted|withdrawn)\b", title, re.IGNORECASE) and "retraction" not in notices:
        notices.append("retraction")
    title = re.sub(r"^\W*(?:retracted|withdrawn)(?: article)?\W+", "", title, flags=re.IGNORECASE)
    return {"source": "crossref", "title": title, "subtitle": subtitle,
            "original_title": " ".join(message.get("original-title") or []),
            "year": parts[0][0] if parts[0] else None, "doi": (message.get("DOI") or "").casefold(),
            "first_author": next((a.get("family") or a.get("name") for a in message.get("author") or []), None),
            "notices": notices}


def _pubmed_record(entry):
    types = {t.casefold() for t in entry.get("pubtype") or []}
    year = re.match(r"\d{4}", entry.get("pubdate") or "")
    author = next((a.get("name", "") for a in entry.get("authors") or []), "")
    return {"source": "pubmed", "title": entry.get("title", ""), "subtitle": "", "original_title": entry.get("vernaculartitle", ""),
            "year": int(year[0]) if year else None,
            "doi": next((i["value"].casefold() for i in entry.get("articleids") or [] if i.get("idtype") == "doi"), None),
            "first_author": author.rsplit(" ", 1)[0] or None,
            "notices": ["retraction"] if "retracted publication" in types else []}


def _compare(reference, record):
    text = reference["text"]
    overlap = max(title_overlap(record["title"], text), title_overlap(record["original_title"], text))
    differences = []
    years = {int(y) for y in re.findall(r"\b(?:19|20)\d{2}\b", DOI.sub(" ", text))}
    if record["year"] and years and not any(abs(y - record["year"]) <= 1 for y in years):
        differences.append(f"năm đăng ký {record['year']}")
    if record["first_author"]:
        wanted = _tokens(record["first_author"])
        if wanted and not set(wanted) & set(_tokens(text)):
            differences.append(f"tác giả đầu đăng ký {record['first_author']}")
    if overlap >= 0.85:
        return ("DETAILS_DIFFER" if differences else "MATCHED"), overlap, differences
    # A translated title cannot be compared word by word.
    if VIETNAMESE.search(text) and not VIETNAMESE.search(record["title"]) or overlap >= 0.5:
        return "REVIEW", overlap, differences
    return "IDENTIFIER_POINTS_ELSEWHERE", overlap, differences


def check_reference(reference, fetch, search=False):
    result = {**reference, "state": "NO_IDENTIFIER", "records": [], "notices": [], "notice_check": "NOT_DONE", "detail": ""}
    outcomes, unreachable, missing = [], [], []
    if reference["doi"]:
        status, body = fetch("https://api.crossref.org/works/" + quote(reference["doi"], safe=""))
        if status == 200 and body:
            outcomes.append(_crossref_record(body["message"]))
        elif status == 404:
            # Crossref is one agency; the handle server knows DataCite, mEDRA and others.
            status, body = fetch("https://doi.org/api/handles/" + quote(reference["doi"], safe="/"))
            if status == 404 or body and body.get("responseCode") == 100:
                missing.append("DOI")
            elif body and body.get("responseCode") == 1:
                result.update(state="REGISTERED_ELSEWHERE", detail="DOI có thật nhưng không thuộc Crossref; tự đối chiếu nhan đề")
            else:
                unreachable.append("doi.org")
        else:
            unreachable.append("Crossref")
    if reference["pmid"]:
        status, body = fetch("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + reference["pmid"])
        entry = ((body or {}).get("result") or {}).get(reference["pmid"])
        if status == 200 and entry and "error" not in entry:
            outcomes.append(_pubmed_record(entry))
        elif status == 200 and entry:
            missing.append("PMID")
        else:
            unreachable.append("PubMed")
    if not reference["doi"] and not reference["pmid"] and search:
        status, body = fetch("https://api.crossref.org/works?rows=3&query.bibliographic=" + quote(reference["text"][:400]))
        if status == 200 and body:
            ranked = [(title_overlap(r["title"], reference["text"]), r) for r in map(_crossref_record, body["message"]["items"])
                      if len(_tokens(r["title"])) >= 4]
            best = max(ranked, key=lambda pair: pair[0], default=(0, None))
            if best[0] >= 0.85:
                outcomes.append(best[1])
                result["detail"] = f"Tìm thấy DOI {best[1]['doi']}; tác giả xác nhận trước khi thêm"
            else:
                result.update(state="NO_CONFIDENT_RECORD", detail="Không thấy trong Crossref; chưa chứng minh là không có thật")
        else:
            unreachable.append("Crossref")

    # Worst outcome first: a wrong or unregistered identifier must not hide behind a good one.
    severity = ["MATCHED", "DETAILS_DIFFER", "REVIEW", "IDENTIFIER_POINTS_ELSEWHERE"]
    for record in outcomes:
        state, overlap, differences = _compare(reference, record)
        result["records"].append({**record, "title_overlap": round(overlap, 2), "comparison": state})
        result["notices"] = sorted(set(result["notices"]) | set(record["notices"]))
        if result["state"] not in severity or severity.index(state) > severity.index(result["state"]):
            result["state"] = state
            if differences or state != "MATCHED":
                result["detail"] = "; ".join([f"Bản ghi: {record['title']}"] + differences)
    if outcomes:
        result["notice_check"] = "NOTICE_FOUND" if result["notices"] else "NONE_LISTED"
    if missing:
        result.update(state="IDENTIFIER_NOT_REGISTERED", detail=", ".join(missing) + " không tồn tại trong cơ quan đăng ký")
    elif unreachable and result["state"] in ("NO_IDENTIFIER", "MATCHED", "REGISTERED_ELSEWHERE"):
        if not outcomes:
            result["state"] = "UNREACHABLE"
        result["detail"] = "; ".join(filter(None, [result["detail"], "Chưa kiểm được: " + ", ".join(unreachable)]))
    return result


def check_all(references, fetch=None, search=False):
    if fetch is None:
        results = [{**r, "state": "NOT_CHECKED" if r["doi"] or r["pmid"] else "NO_IDENTIFIER", "records": [], "notices": [],
                    "notice_check": "NOT_DONE", "detail": ""} for r in references]
    else:
        results = [check_reference(r, fetch, search) for r in references]
    seen = {}
    for r in results:
        key = r["doi"] or r["pmid"]
        if key:
            seen.setdefault(key, []).append(r["id"])
    counts = {}
    for r in results:
        counts[r["state"]] = counts.get(r["state"], 0) + 1
    blocking = [r["id"] for r in results if r["state"] in ("IDENTIFIER_POINTS_ELSEWHERE", "IDENTIFIER_NOT_REGISTERED")
                or set(r["notices"]) & SERIOUS]
    return {"mode": "offline" if fetch is None else "online", "total": len(results), "states": counts,
            "must_resolve": blocking, "duplicates": {k: v for k, v in seen.items() if len(v) > 1}, "references": results,
            "scope": "Chỉ xác minh tài liệu có thật và đúng định danh; chưa xác minh nguồn có đỡ mệnh đề được trích."}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path)
    parser.add_argument("--online", action="store_true", help="tra DOI/PMID ở Crossref, doi.org và PubMed")
    parser.add_argument("--search", action="store_true", help="gửi cả dòng tham khảo không có định danh lên Crossref")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.search and not args.online:
        parser.error("--search cần --online")
    try:
        references = load_references(args.path)
    except ValueError as error:
        print(f"BLOCKED: {error}", file=sys.stderr)
        return 2
    report = check_all(references, http_json if args.online else None, args.search)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"{report['mode']}: {report['total']} tài liệu; " + ", ".join(f"{k} {v}" for k, v in sorted(report["states"].items())))
        for r in report["references"]:
            if r["state"] != "MATCHED" or r["notices"]:
                print(f"[{r['id']}] {r['state']} {' '.join(r['notices'])}\n    {r['text'][:160]}\n    {r['detail']}")
        for key, ids in report["duplicates"].items():
            print(f"Trùng {key}: {', '.join(ids)}")
        print(report["scope"])
    return 1 if report["must_resolve"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
