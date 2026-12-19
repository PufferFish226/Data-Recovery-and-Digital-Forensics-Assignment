Requirements
Python 3.8+, plus pillow, python-docx and openpyxl:

python dftool.py hash      demo
python dftool.py meta      demo
python dftool.py search    demo
python dftool.py timeline  demo
python dftool.py report    demo --case NW-2026-014 --manifest demo_manifest.json
Reports are written to reports/ as JSON and HTML.


dftool.py       command-line entry point
tools/          hash.py, metadata.py, scan.py, report.py
demo/           synthetic exhibit
demo_manifest.json
reports/        generated reports
