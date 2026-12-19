#!/usr/bin/env python3
"""DFTool 0.2 - a small forensic triage tool for the course project.

Five subcommands, all offline and dependency-light:

  hash     MD5/SHA-256 of every file in an exhibit
  meta     size, timestamps, image EXIF and OOXML document properties
  search   keyword counts per file over text-extractable content
  timeline MACB timeline (UTC) for the exhibit
  report   run hash + meta + search + timeline and write JSON/HTML reports

Usage:
  python dftool.py hash     evidence/
  python dftool.py report   evidence/ --case NW-2026-014 --manifest evidence/manifest.json
"""
import argparse
import os
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import hash as hashing
from tools import metadata, report, scan

DEFAULT_TERMS = ["confidential", "falcon", "account", "ssn", "555-"]


def files_in(folder):
    return [os.path.join(folder, n) for n in sorted(os.listdir(folder))
            if os.path.isfile(os.path.join(folder, n))]


def cmd_hash(args):
    rows = []
    for path in files_in(args.exhibit):
        md5, sha = hashing.calculate_hashes(path)
        print(f"{os.path.basename(path)}  ({os.path.getsize(path)} bytes)")
        print(f"    MD5     {md5}")
        print(f"    SHA-256 {sha}")
        rows.append({"file": os.path.basename(path), "md5": md5, "sha256": sha})
    print(f"\n{len(rows)} files hashed")
    return rows


def cmd_meta(args):
    for path in files_in(args.exhibit):
        print(f"\n== {os.path.basename(path)}")
        for k, v in metadata.file_metadata(path).items():
            print(f"   {k:<22}{v}")


def cmd_search(args):
    terms = args.term or DEFAULT_TERMS
    index = scan.keyword_index(args.exhibit, terms)
    print(f"{'FILE':<32}" + "".join(f"{t[:6]:>10}" for t in terms))
    for name, info in index.items():
        short = name if len(name) <= 32 else name[:29] + "..."
        if info["text"]:
            print(f"{short:<32}" + "".join(f"{info['hits'].get(t, 0):>10}" for t in terms))
        else:
            print(f"{short:<32}" + "".join(f"{'-':>10}" for _ in terms))


def cmd_timeline(args):
    rows = scan.build_timeline(args.exhibit)
    print(f"{'TIME (UTC)':<22}{'ACTION':<10}FILE")
    for r in rows:
        print(f"{r['utc']:<22}{r['action']:<10}{r['file']}")
    print(f"\n{len(rows)} events, window {rows[0]['utc']} .. {rows[-1]['utc']}" if rows else "no events")


def cmd_report(args):
    t0 = time.time()
    case = {
        "case": args.case,
        "exhibit": os.path.abspath(args.exhibit),
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "hashes": [], "metadata": {}, "terms": args.term or DEFAULT_TERMS,
        "keywords": {}, "timeline": [], "window": (None, None), "verification": [],
    }
    for path in files_in(args.exhibit):
        md5, sha = hashing.calculate_hashes(path)
        name = os.path.basename(path)
        case["hashes"].append({"file": name, "md5": md5, "sha256": sha})
        case["metadata"][name] = metadata.file_metadata(path)
    case["keywords"] = scan.keyword_index(args.exhibit, case["terms"])
    case["timeline"] = scan.build_timeline(args.exhibit)
    case["window"] = scan.timeline_window(case["timeline"])

    if args.manifest:
        import json
        with open(args.manifest, encoding="utf-8") as f:
            manifest = json.load(f)
        case["verification"] = hashing.verify_against_manifest(args.exhibit, manifest)

    os.makedirs(args.outdir, exist_ok=True)
    stem = args.case.replace(" ", "_")
    report.write_json(case, os.path.join(args.outdir, f"{stem}_report.json"))
    report.write_html(case, os.path.join(args.outdir, f"{stem}_report.html"))

    print("==", args.case)
    print(report.summarise(case))
    print(f"elapsed {time.time() - t0:.2f} s")
    print("json:", case["report_json"])
    print("html:", case["report_html"])
    if case["verification"]:
        print("integrity:", "all hashes unchanged"
              if all(v["match"] for v in case["verification"]) else "MISMATCH")


def main(argv=None):
    p = argparse.ArgumentParser(description="DFTool - forensic triage utility")
    sub = p.add_subparsers(dest="cmd", required=True)

    for name, fn, helptext in (
        ("hash", cmd_hash, "hash every file in the exhibit"),
        ("meta", cmd_meta, "show metadata for every file"),
        ("search", cmd_search, "keyword counts over text content"),
        ("timeline", cmd_timeline, "MACB timeline in UTC"),
        ("report", cmd_report, "full triage and report generation"),
    ):
        sp = sub.add_parser(name, help=helptext)
        sp.add_argument("exhibit", help="folder holding the exhibit")
        sp.add_argument("--term", action="append", help="keyword (repeatable)")
        if name == "report":
            sp.add_argument("--case", default="CASE-001")
            sp.add_argument("--manifest", help="JSON {filename: sha256} from acquisition")
            sp.add_argument("--outdir", default="reports")
        sp.set_defaults(func=fn)

    args = p.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
