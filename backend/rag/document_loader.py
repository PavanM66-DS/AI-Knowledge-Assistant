from pathlib import Path
from pypdf import PdfReader


def load_document(file_path: str) -> str:

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":

        reader = PdfReader(str(path))

        pages = []

        for page in reader.pages:
            text = page.extract_text() or ""
            pages.append(text)

        return "\n".join(pages)

    elif extension == ".txt":

        return path.read_text(encoding="utf-8")

    else:
        raise ValueError("Only PDF and TXT files are supported.")