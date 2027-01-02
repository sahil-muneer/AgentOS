"""
AgentOS v0.8.0
Document Intelligence Module
PDF and TXT Document Reader

Developer: Sahil Muneer Nowsheri
"""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


# =========================================
# DOCUMENT CONFIGURATION
# =========================================

MAX_FILE_SIZE = 10 * 1024 * 1024

MAX_PDF_PAGES = 200

MAX_TEXT_CHARACTERS = 500_000

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".txt"
}


# =========================================
# DOCUMENT EXCEPTION
# =========================================

class DocumentError(ValueError):

    """Raised when a document cannot be processed."""

    pass


# =========================================
# DOCUMENT PAGE MODEL
# =========================================

@dataclass(frozen=True)
class DocumentPage:

    page_number: int
    text: str


# =========================================
# EXTRACTED DOCUMENT MODEL
# =========================================

@dataclass(frozen=True)
class ExtractedDocument:

    filename: str
    file_type: str
    file_size: int
    total_pages: int
    pages: tuple[DocumentPage, ...]

    @property
    def full_text(self):

        return "\n\n".join(
            page.text
            for page in self.pages
        )

    @property
    def total_characters(self):

        return len(self.full_text)

    @property
    def total_words(self):

        return len(self.full_text.split())


# =========================================
# DOCUMENT READER
# =========================================

class DocumentReader:

    def extract(
        self,
        filename: str,
        content: bytes
    ) -> ExtractedDocument:

        if not filename or not filename.strip():

            raise DocumentError(
                "Document filename is required."
            )

        filename = Path(
            filename.replace("\\", "/")
        ).name.strip()

        extension = Path(filename).suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:

            raise DocumentError(
                "Unsupported file type. "
                "Only PDF and TXT files are allowed."
            )

        if not content:

            raise DocumentError(
                "The uploaded document is empty."
            )

        if len(content) > MAX_FILE_SIZE:

            raise DocumentError(
                "Document exceeds the 10 MB size limit."
            )

        if extension == ".pdf":

            pages, total_pages = self._extract_pdf(
                content
            )

        else:

            pages, total_pages = self._extract_txt(
                content
            )

        if not pages:

            raise DocumentError(
                "No readable text was found."
            )

        document = ExtractedDocument(
            filename=filename,
            file_type=extension.lstrip("."),
            file_size=len(content),
            total_pages=total_pages,
            pages=tuple(pages)
        )

        if document.total_characters > MAX_TEXT_CHARACTERS:

            raise DocumentError(
                "Extracted text exceeds the character limit."
            )

        return document

    # =========================================
    # PDF TEXT EXTRACTION
    # =========================================

    def _extract_pdf(self, content: bytes):

        if not content.startswith(b"%PDF-"):

            raise DocumentError(
                "Invalid PDF file."
            )

        try:

            reader = PdfReader(
                BytesIO(content)
            )

            if reader.is_encrypted:

                raise DocumentError(
                    "Encrypted PDFs are not supported."
                )

            total_pages = len(reader.pages)

            if total_pages > MAX_PDF_PAGES:

                raise DocumentError(
                    "PDF exceeds the 200-page limit."
                )

            pages = []

            total_characters = 0

            for number, page in enumerate(
                reader.pages,
                start=1
            ):

                text = page.extract_text() or ""

                text = self._clean_text(text)

                if not text:

                    continue

                total_characters += len(text)

                if total_characters > MAX_TEXT_CHARACTERS:

                    raise DocumentError(
                        "PDF text exceeds the character limit."
                    )

                pages.append(
                    DocumentPage(
                        page_number=number,
                        text=text
                    )
                )

            if not pages:

                raise DocumentError(
                    "No readable PDF text found. "
                    "Scanned documents may require OCR."
                )

            return pages, total_pages

        except DocumentError:

            raise

        except Exception as error:

            raise DocumentError(
                "Unable to read PDF document."
            ) from error

    # =========================================
    # TXT TEXT EXTRACTION
    # =========================================

    def _extract_txt(self, content: bytes):

        try:

            text = content.decode("utf-8-sig")

        except UnicodeDecodeError as error:

            raise DocumentError(
                "TXT documents must use UTF-8 encoding."
            ) from error

        if "\x00" in text:

            raise DocumentError(
                "Invalid text document."
            )

        text = self._clean_text(text)

        if not text:

            raise DocumentError(
                "Text document contains no readable content."
            )

        if len(text) > MAX_TEXT_CHARACTERS:

            raise DocumentError(
                "Text exceeds the character limit."
            )

        pages = [
            DocumentPage(
                page_number=1,
                text=text
            )
        ]

        return pages, 1

    # =========================================
    # TEXT CLEANING
    # =========================================

    @staticmethod
    def _clean_text(text: str) -> str:

        text = text.replace("\r\n", "\n")

        text = text.replace("\r", "\n")

        text = text.replace("\x00", "")

        lines = [
            line.rstrip()
            for line in text.splitlines()
        ]

        return "\n".join(lines).strip()