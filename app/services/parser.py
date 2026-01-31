import base64
import io
from typing import Optional
import pypdf
import docx

class CVParser:
    @staticmethod
    def decode_base64(base64_string: str) -> bytes:
        """Decodes base64 string, handling potential data URI schemes."""
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]
        return base64.decodebytes(base64_string.encode('utf-8'))

    @staticmethod
    def extract_text_from_pdf(file_bytes: bytes) -> str:
        try:
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            text = []
            for page in reader.pages:
                text.append(page.extract_text() or "")
            return "\n".join(text)
        except Exception as e:
            return f"Error extracting PDF: {str(e)}"

    @staticmethod
    def extract_text_from_docx(file_bytes: bytes) -> str:
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            return "\n".join([para.text for para in doc.paragraphs])
        except Exception as e:
            return f"Error extracting DOCX: {str(e)}"

    @classmethod
    def parse_cv(cls, base64_content: str, filename_hint: str = "cv.pdf") -> str:
        """Parses CV content and returns raw text."""
        file_bytes = cls.decode_base64(base64_content)
        
        # Simple detection based on hint or magic bytes could be added
        if filename_hint.lower().endswith(".docx"):
            return cls.extract_text_from_docx(file_bytes)
        else:
            # Default to PDF
            return cls.extract_text_from_pdf(file_bytes)
