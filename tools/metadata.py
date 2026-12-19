"""tools/metadata.py - file metadata and EXIF extraction.

Uses Pillow for images and small built-in parsers for the formats used in the lab,
returning a {readable key: string value} structure.
"""
import os
import zipfile
from datetime import datetime, timezone

try:
    from PIL import Image
    from PIL.ExifTags import GPSTAGS, TAGS
    HAVE_PIL = True
except ImportError:                 # Pillow is optional at runtime
    HAVE_PIL = False


def _utc(dt):
    """Naive timestamps are treated as local time and normalised to UTC."""
    if dt.tzinfo is None:
        dt = dt.astimezone()
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _clean(key):
    return key.replace("-", " ").replace("_", " ").title()


def file_metadata(file_path):
    """Size, timestamps and type-specific metadata for one file."""
    out = {"Path": file_path}
    try:
        st = os.stat(file_path)
    except OSError:
        return {"Error": "File not found."}
    out["Size"] = f"{st.st_size} bytes"
    out["Modified"] = _utc(datetime.fromtimestamp(st.st_mtime))
    out["Accessed"] = _utc(datetime.fromtimestamp(st.st_atime))
    out["Created"] = _utc(datetime.fromtimestamp(st.st_ctime))
    out["Extension"] = os.path.splitext(file_path)[1].lower() or "(none)"

    ext = out["Extension"]
    try:
        if ext in (".jpg", ".jpeg", ".png") and HAVE_PIL:
            out.update(_image_metadata(file_path))
        elif ext in (".docx", ".xlsx", ".pptx", ".zip"):
            out.update(_zip_metadata(file_path))
    except Exception as exc:                       # a broken file must not stop the scan
        out["Error"] = f"{type(exc).__name__}"
    return out


def _image_metadata(file_path):
    out = {}
    with Image.open(file_path) as im:
        out["Image Size"] = f"{im.width}x{im.height}"
        out["Image Mode"] = im.mode
        ex = im.getexif()
        for tag, val in ex.items():
            name = TAGS.get(tag, str(tag))
            if name in ("Make", "Model", "DateTime", "Software",
                        "ImageDescription", "Orientation"):
                out[_clean(name)] = str(val)
        gps = ex.get_ifd(34853)
        if gps:
            for tag, val in gps.items():
                name = GPSTAGS.get(tag, str(tag))
                if name in ("GPSLatitude", "GPSLongitude", "GPSLatitudeRef", "GPSLongitudeRef"):
                    out[_clean(name)] = str(val)
    return out


def _zip_metadata(file_path):
    """Container metadata for OOXML and plain ZIP files."""
    out = {}
    with zipfile.ZipFile(file_path) as z:
        names = z.namelist()
        out["Archive Members"] = str(len(names))
        if "docProps/core.xml" in names:
            xml = z.read("docProps/core.xml").decode("utf-8", "replace")
            for tag, key in (("dc:creator", "Author"), ("dc:title", "Title"),
                             ("cp:lastModifiedBy", "Last Modified By"),
                             ("dcterms:created", "Document Created")):
                start = xml.find(f"<{tag}")
                if start == -1:
                    continue
                start = xml.find(">", start) + 1
                end = xml.find(f"</{tag}>", start)
                if end > start:
                    out[key] = xml[start:end].strip()
    return out
