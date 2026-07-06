"""
pdf_reader.py
-------------
Handles extraction of text from uploaded PDF resumes.

Uses pdfplumber (more reliable than PyPDF2 for real-world resumes with
columns, tables, and mixed fonts) with a PyPDF2 fallback so the app
doesn't crash on unusual PDFs.
"""

import io
import streamlit as st


def extract_text(uploaded_file) -> str:
    """
    Extract text content from a Streamlit-uploaded PDF file.

    Args:
        uploaded_file: A file-like object from st.file_uploader.

    Returns:
        The extracted text as a single string. Returns an empty
        string (and shows a warning) if extraction fails completely.
    """
    file_bytes = uploaded_file.read()

    text = _extract_with_pdfplumber(file_bytes)

    if not text.strip():
        text = _extract_with_pypdf2(file_bytes)

    if not text.strip():
        st.warning(
            "Could not extract any text from this PDF. "
            "It may be a scanned image without a text layer."
        )

    return text.strip()


def _extract_with_pdfplumber(file_bytes: bytes) -> str:
    try:
        import pdfplumber

        pages_text = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                pages_text.append(page_text)
        return "\n".join(pages_text)
    except Exception:
        return ""


def _extract_with_pypdf2(file_bytes: bytes) -> str:
    try:
        from PyPDF2 import PdfReader

        reader = PdfReader(io.BytesIO(file_bytes))
        pages_text = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages_text)
    except Exception:
        return ""