import fitz   # PyMuPDF
import os

def load_all_pdfs(directory: str = 'strategy_pdfs') -> list[str]:
    all_text = []
    for fname in os.listdir(directory):
        if not fname.endswith('.pdf'):
            continue
        doc = fitz.open(os.path.join(directory, fname))
        for page in doc:
            text = page.get_text('text').strip()
            if text:
                all_text.append(text)
        doc.close()
    return all_text
