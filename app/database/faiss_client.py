# app/database/faiss_client.py
from __future__ import annotations

import os
import errno
from pathlib import Path
from typing import List, Tuple, Optional

import faiss
import numpy as np

from app.config import settings


def _ensure_dir(p: Path) -> None:
    try:
        p.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        if e.errno != errno.EEXIST:
            raise


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    with tmp.open("wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def _atomic_save_npy(path: Path, arr: np.ndarray) -> None:
    """
    Save .npy atomically without numpy auto-appending '.npy'.
    """
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    with tmp.open("wb") as f:
        np.save(f, arr, allow_pickle=True)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


class FaissStore:
    """
    Per-(user_id, doc_id) indices.

    storage/faiss/<user_id>/<doc_id>/{index.faiss,texts.npy,dim.txt}
    """

    def __init__(self, user_id: str, doc_id: Optional[str] = None) -> None:
        self.user_id = str(user_id)
        self.doc_id = str(doc_id) if doc_id else None
        self.user_dir = Path(settings.FAISS_DIR) / self.user_id
        _ensure_dir(self.user_dir)
        self.doc_dir = self.user_dir / self.doc_id if self.doc_id else None
        if self.doc_dir:
            _ensure_dir(self.doc_dir)

    def _index_path(self) -> Path:
        assert self.doc_dir is not None
        return self.doc_dir / "index.faiss"

    def _texts_path(self) -> Path:
        assert self.doc_dir is not None
        return self.doc_dir / "texts.npy"

    def _dim_path(self) -> Path:
        assert self.doc_dir is not None
        return self.doc_dir / "dim.txt"

    def _load_index(self, dim: Optional[int] = None) -> faiss.Index:
        p = self._index_path()
        if p.exists():
            return faiss.read_index(str(p))
        if dim is None:
            raise ValueError("Embedding dimension required to initialize new FAISS index.")
        return faiss.IndexFlatIP(int(dim))  # cosine via IP on L2-normalized vectors

    def _load_texts(self) -> List[str]:
        p = self._texts_path()
        if not p.exists():
            return []
        arr = np.load(p, allow_pickle=True)
        return [str(x) for x in arr.tolist()]

    def _save_all(self, index: faiss.Index, texts: List[str]) -> None:
        faiss_bytes = faiss.serialize_index(index)
        _atomic_write_bytes(self._index_path(), faiss_bytes)

        arr = np.array(texts, dtype=object)
        _atomic_save_npy(self._texts_path(), arr)

        dim_p = self._dim_path()
        dim_p.parent.mkdir(parents=True, exist_ok=True)
        with dim_p.open("w") as f:
            f.write(str(index.d))

    def add_embeddings(
        self,
        embs: List[List[float]],
        texts: List[str],
        *,
        doc_id: Optional[str] = None,
    ) -> int:
        target_doc = doc_id or self.doc_id
        if not target_doc:
            raise ValueError("doc_id is required for add_embeddings().")

        self.doc_id = target_doc
        self.doc_dir = self.user_dir / self.doc_id
        _ensure_dir(self.doc_dir)

        embs_np = np.asarray(embs, dtype=np.float32)
        norms = np.linalg.norm(embs_np, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        embs_np = embs_np / norms

        idx = self._load_index(dim=embs_np.shape[1])
        existing_texts = self._load_texts()

        idx.add(embs_np)
        all_texts = existing_texts + [str(t) for t in texts]

        self._save_all(idx, all_texts)
        return len(texts)

    def search(
        self,
        query_emb: List[float],
        k: int = 4,
        *,
        doc_id: Optional[str] = None,
    ) -> List[Tuple[str, float]]:
        q = np.asarray(query_emb, dtype=np.float32).reshape(1, -1)
        q_norm = np.linalg.norm(q, axis=1, keepdims=True)
        if q_norm[0, 0] != 0:
            q = q / q_norm

        target_doc = doc_id or self.doc_id
        if target_doc:
            ddir = self.user_dir / str(target_doc)
            ip, tp = ddir / "index.faiss", ddir / "texts.npy"
            if not ip.exists() or not tp.exists():
                return []
            idx = faiss.read_index(str(ip))
            texts = np.load(tp, allow_pickle=True).tolist()
            if idx.ntotal == 0 or not texts:
                return []
            D, I = idx.search(q, int(max(1, k)))
            out: List[Tuple[str, float]] = []
            for j, vid in enumerate(I[0]):
                if vid == -1:
                    continue
                if 0 <= vid < len(texts):
                    out.append((str(texts[int(vid)]), float(D[0][j])))
            return out

        # merge across docs (fallback/back-compat)
        results: List[Tuple[str, float]] = []
        for d in self.user_dir.iterdir():
            if not d.is_dir():
                continue
            ip, tp = d / "index.faiss", d / "texts.npy"
            if not ip.exists() or not tp.exists():
                continue
            idx = faiss.read_index(str(ip))
            if idx.ntotal == 0:
                continue
            texts = np.load(tp, allow_pickle=True).tolist()
            D, I = idx.search(q, int(max(1, k)))
            for j, vid in enumerate(I[0]):
                if vid == -1:
                    continue
                if 0 <= vid < len(texts):
                    results.append((str(texts[int(vid)]), float(D[0][j])))
        results.sort(key=lambda x: x[1], reverse=True)
        return results[: int(max(1, k))]

    def list_documents(self) -> List[str]:
        docs = []
        for d in self.user_dir.iterdir():
            if d.is_dir() and (d / "index.faiss").exists():
                docs.append(d.name)
        return sorted(docs)
