"""Manuals -> searchable chunks -> grounded answers.

Flow: file (PDF / markdown / text) -> pages -> chunks -> Chroma (stored on disk)
      question -> closest chunks -> local LLM answers using ONLY those chunks.
"""
import re
import time
from pathlib import Path

import chromadb

from . import config

NOT_FOUND = "I can't find this in the manuals. Please ask your supervisor."

_embedding_function = None  # tests can swap this for a tiny offline one
_collection = None          # opened once and reused (loading the embedding model is slow)


def set_embedding_function(fn):
    global _embedding_function, _collection
    _embedding_function = fn
    _collection = None


def collection():
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
        kwargs = {"name": "manuals"}
        if _embedding_function is not None:
            kwargs["embedding_function"] = _embedding_function
        _collection = client.get_or_create_collection(**kwargs)
    return _collection


# ---------- reading files ----------

def read_pages(path: Path):
    """Return a list of (page_number, text). Markdown and text files are one 'page' per section."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        pages = [(i + 1, (p.extract_text() or "").strip()) for i, p in enumerate(reader.pages)]
        pages = [(n, t) for n, t in pages if t]
        if not pages:
            raise ValueError("This PDF has no readable text. Scanned PDFs need OCR first.")
        return pages
    text = path.read_text(errors="ignore")
    if suffix == ".md":
        sections = [s.strip() for s in re.split(r"(?m)^## ", text)[1:]]
        if sections:
            return [(0, "## " + s) for s in sections]
    return [(0, text.strip())] if text.strip() else []


def chunk_text(text, size=900, overlap=150):
    """Split on paragraph breaks, then pack pieces up to `size` characters."""
    text = re.sub(r"[ \t]+", " ", text)
    pieces = [p.strip() for p in re.split(r"\n\s*\n|\n(?=[A-Z0-9][^\n]{0,80}\n)", text) if p.strip()]
    chunks, current = [], ""
    for piece in pieces:
        if len(current) + len(piece) + 1 <= size:
            current = f"{current}\n{piece}".strip()
            continue
        if current:
            chunks.append(current)
        while len(piece) > size:  # a single huge paragraph
            chunks.append(piece[:size])
            piece = piece[size - overlap:]
        current = piece
    if current:
        chunks.append(current)
    return chunks


# ---------- storing ----------

def ingest(path: Path, source: str):
    """(Re)index one file. Returns how many chunks and pages were stored."""
    pages = read_pages(path)
    col = collection()
    col.delete(where={"source": source})

    ids, docs, metas = [], [], []
    uploaded = int(time.time())
    for page, text in pages:
        for n, chunk in enumerate(chunk_text(text)):
            ids.append(f"{source}::{page}::{n}")
            docs.append(chunk)
            metas.append({"source": source, "page": page, "uploaded_at": uploaded})
    if not docs:
        raise ValueError("No text could be read from this file.")
    for i in range(0, len(docs), 64):
        col.add(ids=ids[i:i + 64], documents=docs[i:i + 64], metadatas=metas[i:i + 64])
    return {"chunks": len(docs), "pages": len(pages)}


def delete_source(source: str):
    collection().delete(where={"source": source})
    f = config.MANUALS_DIR / source
    if f.exists():
        f.unlink()


def list_sources():
    data = collection().get(include=["metadatas"])
    found = {}
    for m in data["metadatas"] or []:
        s = found.setdefault(m["source"], {"name": m["source"], "chunks": 0, "pages": 0,
                                           "uploaded_at": m.get("uploaded_at", 0)})
        s["chunks"] += 1
        s["pages"] = max(s["pages"], m.get("page", 0))
    out = []
    for s in found.values():
        f = config.MANUALS_DIR / s["name"]
        s["size_kb"] = round(f.stat().st_size / 1024) if f.exists() else None
        out.append(s)
    return sorted(out, key=lambda s: s["uploaded_at"], reverse=True)


class LLMUnavailable(Exception):
    """Ollama isn't running or the model isn't installed."""


def _ask_llm(prompt: str) -> str:
    try:
        import ollama

        response = ollama.chat(
            model=config.LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.1},
        )
        return response["message"]["content"].strip()
    except Exception as e:  # Ollama not running or model missing
        raise LLMUnavailable(
            "The assistant's language model isn't running. Start the Ollama app and try again."
        ) from e


def _tidy(text: str) -> str:
    """Remove filler steps such as '4: (Not necessary)' and tidy the numbering of what is left."""
    kept = []
    for line in text.splitlines():
        body = re.sub(r"^\s*(step\s*)?\d+\s*[.:)]\s*", "", line, flags=re.I)
        if body != line and (not body.strip() or re.fullmatch(r"\(.*\)\.?", body.strip())):
            continue  # a numbered line with nothing real in it
        kept.append(line)
    text = "\n".join(kept)
    text = re.sub(r"^\s*step\s*(\d+)\s*[:.)]\s*", r"\1. ", text, flags=re.I | re.M)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def answer(question: str, machine_context: str = "", search_hint: str = ""):
    col = collection()
    if col.count() == 0:
        return {"answer": "No manuals have been uploaded yet. Ask an admin to add one.", "sources": []}

    result = col.query(query_texts=[f"{question} {search_hint}".strip()], n_results=min(4, col.count()))
    docs, metas = result["documents"][0], result["metadatas"][0]

    excerpts = []
    for i, (d, m) in enumerate(zip(docs, metas), 1):
        where = f"{m['source']}, page {m['page']}" if m["page"] else m["source"]
        excerpts.append(f"[{i}] ({where})\n{d}")

    context_block = f"Machine the worker is looking at:\n{machine_context}\n\n" if machine_context else ""
    prompt = (
        "You are a maintenance assistant for factory workers. Answer using ONLY the manual "
        "excerpts below. Be clear and practical.\n"
        "Rules:\n"
        "- Find the ONE manual section that best matches the question and base the whole answer on it.\n"
        "- Step 1 must be the fix or action that section gives for the problem. Never start with a check "
        "or an explanation of how to calculate something.\n"
        "- Use only as many short numbered steps as the manual gives (never more than 5), most important first. "
        "Never write filler or placeholder steps.\n"
        "- If a machine is described, use its numbers and the problem flagged on it.\n"
        "- Leave out unrelated procedures (lockout, emergency stop) unless the question asks for them.\n"
        "- Do not mention page numbers, section numbers or document codes in your steps.\n"
        "- Do not invent numbers or procedures.\n"
        f"- If the excerpts don't contain the answer, reply exactly: {NOT_FOUND}\n\n"
        f"{context_block}Manual excerpts:\n" + "\n\n".join(excerpts) +
        f"\n\nQuestion: {question}\nAnswer:"
    )
    text = _tidy(_ask_llm(prompt))

    sources = []
    if "can't find this in the manuals" not in text.lower():
        seen = set()
        for d, m in zip(docs, metas):
            key = (m["source"], m["page"])
            if key in seen:
                continue
            seen.add(key)
            sources.append({"source": m["source"], "page": m["page"],
                            "snippet": d[:180].replace("\n", " ")})
    return {"answer": text, "sources": sources}
