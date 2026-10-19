"""Upload and verify Chapter 4 crop candidates in Supabase Storage.

The original PDF stays on the GitHub runner. No public URL is inserted unless
an actual PNG was retrieved and its SHA-256 matches the candidate file.
"""
import hashlib
import json
import os
import pathlib
import re
import sys
from urllib.parse import quote

import requests

CHAPTER = "89087082-8c54-474e-a7b2-6ecf46e022e2"
URL = "https://xuzzwexknlfkifsjkyyy.supabase.co"
BUCKET = "textbook-figures"

def main(folder):
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if not key:
        raise RuntimeError("GitHub secret SUPABASE_SERVICE_ROLE_KEY not set; upload skipped")
    folder = pathlib.Path(folder)
    items = json.loads((folder / "figure_candidates.json").read_text())
    pages = {x["page"]: x for x in json.loads((folder / "pages.json").read_text())}
    if len(items) != 30 or len(set(x["label"] for x in items)) != 30:
        raise RuntimeError("Unexpected candidate inventory; refusing partial import")
    sess = requests.Session()
    sess.headers.update({"apikey": key, "Authorization": "Bearer " + key})
    report = {"chapter_id": CHAPTER, "uploaded": [], "failed": []}
    for item in items:
        label = item["label"]
        try:
            if not re.fullmatch(r"(?:Fig\\.|Table) 4\\.\\d{1,2}", label):
                raise ValueError("Bad label: " + label)
            page = int(item["page"])
            data = (folder / item["candidate_png"]).read_bytes()
            if not data.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
                raise ValueError("Not a PNG")
            sha = hashlib.sha256(data).hexdigest()
            stub = label.replace("Fig.", "Fig").replace(".", "_").replace(" ", "_")
            path = f"{CHAPTER}/p{page:02d}_{stub}.png"
            encoded = quote(path, safe="/")
            upload = sess.post(f"{URL}/storage/v1/object/{BUCKET}/{encoded}", data=data,
                headers={"Content-Type": "image/png", "x-upsert": "true"}, timeout=40)
            if upload.status_code not in (200, 201):
                raise RuntimeError(f"Storage upload {upload.status_code}: {upload.text[:180]}")
            public_url = f"{URL}/storage/v1/object/public/{BUCKET}/{encoded}"
            verify = sess.get(public_url, timeout=40)
            if verify.status_code != 200 or hashlib.sha256(verify.content).hexdigest() != sha:
                raise RuntimeError(f"Read-back PNG hash mismatch ({verify.status_code})")
            p = pages[page]
            w, h = p["width"], p["height"]
            bbox = item["suggested_crop_bbox"]
            norm = [round(v * 1000 / (w if i % 2 == 0 else h)) for i, v in enumerate(bbox)]
            row = {"chapter_id": CHAPTER, "page": page, "label": label,
                "caption": item.get("caption_text_layer") or label,
                "inner_labels": [], "box": norm,
                "crop_box": {"pdf_points": bbox, "page_pdf_points": [w, h]},
                "storage_path": path, "image_url": public_url,
                "source_model": "offline-crop-unverified", "check_status": "needs_review",
                "check_notes": "Automated NCERT crop candidate; labels and boundaries not manually approved."}
            db = sess.post(f"{URL}/rest/v1/textbook_figures?on_conflict=chapter_id,label",
                json=row, headers={"Prefer": "resolution=merge-duplicates,return=representation"},
                timeout=30)
            if db.status_code not in (200, 201):
                raise RuntimeError(f"DB upsert {db.status_code}: {db.text[:180]}")
            report["uploaded"].append({"label": label, "page": page, "path": path, "sha256": sha})
            print(f"VERIFIED {label}: {path}", flush=True)
        except Exception as ex:
            report["failed"].append({"label": label, "reason": str(ex)})
            print(f"FAILED {label}: {ex}", file=sys.stderr, flush=True)
    (folder / "bucket_sync_report.json").write_text(json.dumps(report, indent=2))
    print(f"Verified {len(report['uploaded'])}/{len(items)} objects")
    return 0 if not report["failed"] else 1

if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1]))
    except Exception as exc:
        print("UPLOAD BLOCKED:", exc, file=sys.stderr)
        sys.exit(2)
