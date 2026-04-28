"""
DocumentAgent
─────────────
Accepts uploaded files (PDF / image / txt) and returns raw extracted text.
"""

import io


class DocumentAgent:
    def extract(self, uploaded_file) -> str:
        """
        Extract text from a Streamlit UploadedFile object.
        Supports: .pdf, .txt, .png, .jpg, .jpeg
        """
        name = uploaded_file.name.lower()

        if name.endswith(".txt"):
            return self._from_txt(uploaded_file)
        elif name.endswith(".pdf"):
            return self._from_pdf(uploaded_file)
        elif name.endswith((".png", ".jpg", ".jpeg")):
            return self._from_image(uploaded_file)
        else:
            return ""

    # ── Text ─────────────────────────────────────────────────────────────────
    def _from_txt(self, f) -> str:
        return f.read().decode("utf-8", errors="ignore")

    # ── PDF ──────────────────────────────────────────────────────────────────
    def _from_pdf(self, f) -> str:
        try:
            import pdfplumber
            text_parts = []
            with pdfplumber.open(io.BytesIO(f.read())) as pdf:
                for page in pdf.pages:
                    t = page.extract_text()
                    if t:
                        text_parts.append(t)
            return "\n".join(text_parts)
        except ImportError:
            return self._pdf_fallback(f)
        except Exception:
            return ""

    def _pdf_fallback(self, f) -> str:
        """Fallback using PyPDF2 if pdfplumber is not available."""
        try:
            import PyPDF2
            reader = PyPDF2.PdfReader(io.BytesIO(f.read()))
            parts = []
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    parts.append(t)
            return "\n".join(parts)
        except Exception:
            return ""

    # ── Image (OCR) ───────────────────────────────────────────────────────────
    def _from_image(self, f) -> str:
        try:
            from PIL import Image
            import pytesseract
            img = Image.open(io.BytesIO(f.read()))
            return pytesseract.image_to_string(img)
        except ImportError:
            return "[OCR not available. Install Pillow and pytesseract to process images.]"
        except Exception as e:
            return f"[Image processing error: {e}]"
