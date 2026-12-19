DFtool
A small offline forensic triage tool for the course project: hashing, metadata, keyword search, timeline and report generation.

Requirements
Python 3.8+, plus pillow, python-docx and openpyxl:

bash


pip install pillow python-docx openpyxl
Usage
bash


python dftool.py hash      demo
python dftool.py meta      demo
python dftool.py search    demo
python dftool.py timeline  demo
python dftool.py report    demo --case NW-2026-014 --manifest demo_manifest.json
Reports are written to reports/ as JSON and HTML.

Project layout
代码块


dftool.py       command-line entry point
tools/          hash.py, metadata.py, scan.py, report.py
demo/           synthetic exhibit
demo_manifest.json
reports/        generated reports
