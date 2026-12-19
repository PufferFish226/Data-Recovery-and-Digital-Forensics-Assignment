"""tools/scan.py - text extraction, keyword indexing and timeline building.

Supplies two examination functions required by the course - keyword search over an
exhibit and a MACB timeline - using only the standard library.
"""
import csv
import json
import os
import time
from datetime import datetime, timezone

TEXT_EXT = {".txt", ".log", ".csv", ".md", ".json", ".xml", ".html"}


def extract_text(path):
    """Return searchable text, or None for formats this tool does not parse."""
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext in TEXT_EXT:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        if ext == ".docx":
            from docx import Document
            return "\n".join(p.text for p in Document(path).paragraphs)
        if ext == ".xlsx":
            from openpyxl import load_workbook
            wb = load_workbook(path, read_only=True, data_only=True)
            rows = []
            for ws in wb.worksheets:
                for row in ws.iter_rows(values_only=True):
                    rows.append(",".join("" if c is None else str(c) for c in row))
            return "\n".join(rows)
    except Exception:
        return None
    return None


def keyword_index(folder, terms):
    """Count each term per file; returns {file: {term: count}} plus coverage info."""
    index = {}
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue
        text = extract_text(path)
        if text is None:
            index[name] = {"text": False, "hits": {}, "bytes": os.path.getsize(path)}
            continue
        low = text.lower()
        hits = {t: low.count(t.lower()) for t in terms}
        index[name] = {"text": True, "hits": hits, "bytes": len(text)}
    return index


def _utc(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def build_timeline(folder):
    """MACB rows (modified, accessed, created) for every file, oldest first."""
    rows = []
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            continue
        st = os.stat(path)
        for label, ts in (("M", st.st_mtime), ("A", st.st_atime), ("C", st.st_ctime)):
            rows.append({"time": ts, "utc": _utc(ts), "file": name,
                         "action": {"M": "modified", "A": "accessed", "C": "created"}[label]})
    rows.sort(key=lambda r: r["time"])
    return rows


def timeline_window(rows):
    """First and last event time in the timeline."""
    if not rows:
        return None, None
    return rows[0]["utc"], rows[-1]["utc"]
