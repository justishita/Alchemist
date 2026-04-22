import PyPDF2
from typing import List
import os

def extract_text_from_pdfs(pdf_paths: List[str]) -> str:
    extracted_text = ""
    for idx, path in enumerate(pdf_paths):
        try:
            if not os.path.exists(path):
                continue
            with open(path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                extracted_text += f"\n--- PDF {idx+1} ({path}) ---\n"
                # Limit to first 10 pages per PDF to avoid extreme context sizes
                for i in range(min(len(reader.pages), 10)):
                    page = reader.pages[i]
                    text = page.extract_text()
                    if text:
                        extracted_text += text + "\n"
        except Exception as e:
            extracted_text += f"\n[Error reading {path}: {str(e)}]\n"
    return extracted_text
