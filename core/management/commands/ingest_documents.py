# core/management/commands/ingest_documents.py
# =============================================================================
# Django management command: python manage.py ingest_documents [--reset]
#
# Changes from original:
#   1. Deprecated HuggingFaceEmbeddings import fixed (community → langchain_huggingface)
#   2. vector_store.persist() removed — Chroma 0.4+ auto-persists; calling it raises error
#   3. Log saved in finally block — ensures it's written even on partial failures
#   4. Skips unsupported file extensions cleanly with a warning instead of silent ignore
#   5. Incremental add uses Chroma directly; reset path reuses same code (no duplication)
#   6. Minor: extracted _load_file() for readability and isolated error surface
# =============================================================================

import hashlib
import json
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from langchain_community.document_loaders import (
    CSVLoader,
    PyPDFLoader,
    Docx2txtLoader,
    UnstructuredFileLoader,
    UnstructuredExcelLoader
)
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings          # fix #1
from langchain_text_splitters import RecursiveCharacterTextSplitter


LOADER_MAPPING = {
    ".pdf":  PyPDFLoader,
    ".docx": Docx2txtLoader,
    ".doc":  UnstructuredFileLoader,
    ".xlsx": UnstructuredExcelLoader,
    ".xls": UnstructuredExcelLoader,
    ".csv":  CSVLoader,
}


def _file_hash(filepath: Path) -> str:
    """SHA-256 hash of file contents — used to detect changes."""
    h = hashlib.sha256()
    with open(filepath, "rb") as fh:
        while chunk := fh.read(8192):
            h.update(chunk)
    return h.hexdigest()


def _load_file(file_path: Path):
    """
    Loads a single file using the appropriate LangChain loader.
    Returns a list of Documents, or an empty list on failure.
    Raises KeyError if the extension is not in LOADER_MAPPING (caller handles).
    """
    loader_class = LOADER_MAPPING[file_path.suffix.lower()]
    return loader_class(str(file_path)).load()


class Command(BaseCommand):
    help = "Ingests documents into ChromaDB — incremental by default, full reset with --reset."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete the existing vector store and re-ingest everything.",
        )

    def handle(self, *args, **options):
        vector_store_path = Path(settings.CHROMA_DB_PATH)
        log_path = vector_store_path / "ingestion_log.json"

        # ── Reset: wipe existing store ────────────────────────────────────────
        if options["reset"]:
            self.stdout.write(self.style.WARNING("Resetting vector store…"))
            if vector_store_path.exists():
                shutil.rmtree(vector_store_path)
            vector_store_path.mkdir(parents=True, exist_ok=True)
            self.stdout.write(self.style.SUCCESS("Vector store cleared."))

        # ── Load ingestion log ────────────────────────────────────────────────
        processed: dict[str, str] = {}
        if not options["reset"] and log_path.exists():
            with open(log_path) as f:
                processed = json.load(f)

        # ── Step 1: Find new / modified files ────────────────────────────────
        self.stdout.write("Step 1: Scanning knowledge base…")
        knowledge_dir = Path(settings.KNOWLEDGE_BASE_DIR)
        all_files = list(knowledge_dir.rglob("*.*"))

        files_to_process: list[Path] = []
        for fp in all_files:
            ext = fp.suffix.lower()
            if ext not in LOADER_MAPPING:
                self.stdout.write(self.style.WARNING(f"  Skipping unsupported file: {fp.name}"))
                continue
            h = _file_hash(fp)
            if fp.name not in processed or processed[fp.name] != h:
                files_to_process.append(fp)
                processed[fp.name] = h  # stage updated hash; saved in finally

        if not files_to_process:
            self.stdout.write(self.style.SUCCESS("Knowledge base is up to date. Nothing to ingest."))
            return

        self.stdout.write(f"  → {len(files_to_process)} new/modified file(s) found.")

        # ── Step 2: Load documents ────────────────────────────────────────────
        self.stdout.write("Step 2: Loading documents…")
        documents = []
        for fp in files_to_process:
            try:
                docs = _load_file(fp)
                documents.extend(docs)
                self.stdout.write(f"  ✓ {fp.name} ({len(docs)} doc(s))")
            except Exception as exc:
                self.stdout.write(self.style.ERROR(f"  ✗ {fp.name}: {exc}"))

        if not documents:
            self.stdout.write(self.style.ERROR("No content loaded. Aborting ingestion."))
            # Still save log so hashes reflect what we attempted
            self._save_log(log_path, processed)
            return

        # ── Step 3: Split ─────────────────────────────────────────────────────
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_documents(documents)
        self.stdout.write(f"  → {len(chunks)} chunk(s) after splitting.")

        # ── Step 4: Embed & store ─────────────────────────────────────────────
        self.stdout.write("Step 3: Embedding and storing in ChromaDB…")
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
        )
        try:
            vector_store = Chroma(
                persist_directory=str(settings.CHROMA_DB_PATH),
                embedding_function=embeddings,
            )
            vector_store.add_documents(documents=chunks)
            # NOTE: do NOT call vector_store.persist() — Chroma 0.4+ auto-persists  # fix #2
        finally:
            # ── Step 5: Always save the log ───────────────────────────────────
            self._save_log(log_path, processed)                                   # fix #3

        self.stdout.write(self.style.SUCCESS(f"  → {len(chunks)} chunk(s) ingested."))
        self.stdout.write(self.style.SUCCESS("Ingestion complete."))

    # ── Helpers ───────────────────────────────────────────────────────────────
    @staticmethod
    def _save_log(log_path: Path, data: dict) -> None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "w") as f:
            json.dump(data, f, indent=4)