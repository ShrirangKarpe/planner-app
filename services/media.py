"""Host a PDF / video / image in Supabase Storage so its link can go in WhatsApp messages."""
import uuid

from services.helpers import MEDIA_TYPES, safe_filename
from services.supabase_client import get_client

BUCKET = "wedding-media"
MAX_UPLOAD_MB = 50  # Supabase free-plan per-file limit


def media_extensions():
    return sorted(MEDIA_TYPES)


def upload_media(data, filename):
    """Store bytes in the public bucket; returns {'name', 'path', 'url'}."""
    clean = safe_filename(filename)
    ext = clean.rsplit(".", 1)[-1] if "." in clean else ""
    if ext not in MEDIA_TYPES:
        raise ValueError("Only PDF, MP4/MOV/WEBM video and JPG/PNG images can be shared.")
    path = f"{uuid.uuid4().hex[:8]}-{clean}"
    bucket = get_client().storage.from_(BUCKET)
    bucket.upload(path, data, {"content-type": MEDIA_TYPES[ext]})
    return {"name": clean, "path": path, "url": bucket.get_public_url(path)}


def list_media(limit=50):
    """Newest-first files already in the bucket, as [{'name', 'path', 'url'}]."""
    bucket = get_client().storage.from_(BUCKET)
    items = bucket.list("", {"limit": limit, "sortBy": {"column": "created_at", "order": "desc"}}) or []
    files = []
    for item in items:
        path = item.get("name") or ""
        if not path or path.startswith(".") or not item.get("id"):
            continue
        files.append({"name": path.split("-", 1)[1] if "-" in path else path,
                      "path": path, "url": bucket.get_public_url(path)})
    return files
