"""tools/hash.py - evidence hashing.

The MD5/SHA-256 calculation reuses an open-source hash component; SHA-1 and
evidence-level verification were added for this project.
"""
import hashlib
import os

CHUNK = 1 << 16


def calculate_hashes(file_path):
    """MD5 and SHA-256 of a file, or (None, None) if it cannot be read."""
    if not os.path.isfile(file_path):
        return None, None
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for block in iter(lambda: f.read(CHUNK), b""):
                md5.update(block)
                sha256.update(block)
    except OSError:
        return None, None
    return md5.hexdigest(), sha256.hexdigest()


def calculate_sha1(file_path):
    h = hashlib.sha1()
    try:
        with open(file_path, "rb") as f:
            for block in iter(lambda: f.read(CHUNK), b""):
                h.update(block)
    except OSError:
        return None
    return h.hexdigest()


def verify_against_manifest(folder, manifest):
    """Compare every file's SHA-256 with the value recorded at acquisition."""
    results = []
    for name, expected in sorted(manifest.items()):
        path = os.path.join(folder, name)
        _, sha = calculate_hashes(path)
        results.append({"file": name, "expected": expected, "actual": sha,
                        "match": sha == expected})
    return results
