import re
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from .. import config, rag
from ..security import require_roles

router = APIRouter(prefix="/manuals", tags=["manuals"])

ALLOWED = {".pdf", ".md", ".txt"}


@router.get("")
def list_manuals(user=Depends(require_roles("supervisor"))):
    return rag.list_sources()


@router.post("")
def upload_manual(file: UploadFile = File(...), user=Depends(require_roles("supervisor"))):
    name = re.sub(r"[^\w.\- ]", "_", Path(file.filename or "manual.pdf").name).strip()
    if Path(name).suffix.lower() not in ALLOWED:
        raise HTTPException(400, "Upload a PDF, Markdown or text file.")

    target = config.MANUALS_DIR / name
    limit = config.MAX_UPLOAD_MB * 1024 * 1024
    size = 0
    with open(target, "wb") as out:
        while chunk := file.file.read(1024 * 1024):
            size += len(chunk)
            if size > limit:
                out.close()
                target.unlink(missing_ok=True)
                raise HTTPException(413, f"File is larger than {config.MAX_UPLOAD_MB} MB.")
            out.write(chunk)

    if target.suffix.lower() == ".pdf" and not target.read_bytes()[:5].startswith(b"%PDF"):
        target.unlink(missing_ok=True)
        raise HTTPException(400, "That file isn't a real PDF.")

    try:
        stats = rag.ingest(target, name)
    except ValueError as e:
        target.unlink(missing_ok=True)
        raise HTTPException(422, str(e))
    except Exception:
        target.unlink(missing_ok=True)
        raise HTTPException(500, "Couldn't read this file. Try another copy of it.")
    return {"name": name, **stats}


@router.delete("/{name}")
def delete_manual(name: str, user=Depends(require_roles("supervisor"))):
    safe = Path(name).name  # no path tricks
    if safe not in {s["name"] for s in rag.list_sources()}:
        raise HTTPException(404, "Manual not found.")
    rag.delete_source(safe)
    return {"deleted": safe}
