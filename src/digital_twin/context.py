from pathlib import Path

from pypdf import PdfReader


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def read_pdf_file(path: Path) -> str:
    reader = PdfReader(path)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


def load_file_content(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return read_pdf_file(path)
    if suffix in {".txt", ".md"}:
        return read_text_file(path)
    raise ValueError(f"Unsupported file type: {path.suffix}")


def list_context_files(context_dir: Path) -> list[Path]:
    if not context_dir.exists():
        return []

    supported = {".pdf", ".txt", ".md"}
    return sorted(
        path
        for path in context_dir.iterdir()
        if path.is_file() and path.suffix.lower() in supported
    )


def build_context(context_dir: Path) -> str:
    files = list_context_files(context_dir)
    if not files:
        return ""

    sections: list[str] = []
    for path in files:
        content = load_file_content(path)
        if content:
            sections.append(f"## {path.name}\n\n{content}")

    return "\n\n---\n\n".join(sections)
