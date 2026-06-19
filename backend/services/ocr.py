import fitz
import pdfplumber
import pytesseract
from PIL import Image

def extract_text(file_path: str) -> dict:
    """
    Extracts text from a PDF document.
    Attempts digital PDF extraction first. If the extracted text has fewer
    than 50 characters, it falls back to page rasterization and Tesseract OCR.
    """
    digital_text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            digital_text = "".join([p.extract_text() or "" for p in pdf.pages])
    except Exception as e:
        print(f"[OCR] pdfplumber failed: {e}")
        digital_text = ""

    if len(digital_text.strip()) > 50:
        return {"text": digital_text, "method": "pdfplumber"}

    print("[OCR] Digital extraction yielded insufficient text. Running Tesseract OCR...")
    
    # Scanned PDF fallback
    try:
        doc = fitz.open(file_path)
        ocr_text = ""
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=300)
            # Create PIL image from raw samples
            pil_img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            
            # Execute Tesseract
            try:
                page_text = pytesseract.image_to_string(pil_img, lang="hin+eng")
            except Exception as t_err:
                print(f"[OCR] Tesseract failed for page {i+1} using 'hin+eng' package: {t_err}")
                # Fallback to English only
                try:
                    page_text = pytesseract.image_to_string(pil_img, lang="eng")
                except Exception as t_eng_err:
                    print(f"[OCR] Tesseract failed for page {i+1} using 'eng' package: {t_eng_err}")
                    page_text = ""
            
            ocr_text += page_text + "\n"
        
        return {"text": ocr_text, "method": "tesseract"}
    except Exception as e:
        print(f"[OCR] PyMuPDF or Tesseract pipeline failed: {e}")
        # Fallback to any sparse digital text we got
        return {
            "text": digital_text, 
            "method": "failed_fallback_digital", 
            "error": str(e)
        }
