"""
OCR utilities for extracting text from PDFs and images using multiple methods.
"""
import os
import re
import tempfile
from typing import Dict, Tuple, Optional
from PIL import Image

# Try importing OCR libraries with graceful fallback
PYTESSERACT_AVAILABLE = False
PDF2IMAGE_AVAILABLE = False
EASYOCR_AVAILABLE = False
PDFPLUMBER_AVAILABLE = False
PYPDF2_AVAILABLE = False
_easyocr_reader = None

try:
    import pytesseract
    # Check if tesseract is actually available
    try:
        pytesseract.get_tesseract_version()
        PYTESSERACT_AVAILABLE = True
    except:
        PYTESSERACT_AVAILABLE = False
except ImportError:
    PYTESSERACT_AVAILABLE = False

try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

def get_easyocr_reader():
    """Lazy-load EasyOCR reader."""
    global _easyocr_reader
    if _easyocr_reader is None and EASYOCR_AVAILABLE:
        try:
            # EasyOCR is slow on first load - skip it for faster fallback
            # Uncomment below if you want to use EasyOCR (it will be slow first time)
            # _easyocr_reader = easyocr.Reader(['en'], gpu=False)
            _easyocr_reader = False  # Skip EasyOCR for faster processing
        except:
            _easyocr_reader = False
    return _easyocr_reader

def pdf_to_images(pdf_path: str) -> list:
    """Convert PDF to list of PIL Images."""
    if not PDF2IMAGE_AVAILABLE:
        return []
    
    try:
        # Use lower DPI (150 instead of 300) for faster processing
        # Limit to first 2 pages for speed
        images = convert_from_path(pdf_path, dpi=150, fmt='png', first_page=1, last_page=2)
        return images
    except Exception as e:
        print(f"Error converting PDF to images: {e}")
        return []

def extract_text_with_pytesseract(image: Image.Image) -> str:
    """Extract text using pytesseract."""
    if not PYTESSERACT_AVAILABLE:
        return ""
    try:
        # Use faster PSM mode (6 = uniform block of text)
        # Note: timeout parameter may not be available in all pytesseract versions
        try:
            text = pytesseract.image_to_string(image, config='--psm 6 --oem 3', timeout=3)
        except TypeError:
            # Fallback if timeout parameter not supported
            text = pytesseract.image_to_string(image, config='--psm 6 --oem 3')
        return text
    except Exception as e:
        print(f"pytesseract error: {e}")
        return ""

def extract_text_with_easyocr(image: Image.Image) -> str:
    """Extract text using EasyOCR."""
    reader = get_easyocr_reader()
    if not reader:
        return ""
    
    try:
        import numpy as np
        img_array = np.array(image)
        results = reader.readtext(img_array)
        text_lines = [result[1] for result in results]
        return "\n".join(text_lines)
    except Exception as e:
        print(f"EasyOCR error: {e}")
        return ""

def extract_text_from_image(image_path: str, use_easyocr: bool = False) -> str:
    """Extract text from image file."""
    try:
        image = Image.open(image_path).convert('RGB')
        
        if use_easyocr and EASYOCR_AVAILABLE:
            text = extract_text_with_easyocr(image)
            if text.strip():
                return text
        
        # Fallback to pytesseract
        if PYTESSERACT_AVAILABLE:
            text = extract_text_with_pytesseract(image)
            if text.strip():
                return text
        
        # Last resort: try basic extraction from filename
        # Extract any numbers that might be lab values
        filename = os.path.basename(image_path)
        return filename  # At least return filename for pattern matching
    except Exception as e:
        print(f"Error extracting text from image: {e}")
        return ""

def extract_text_from_pdf(pdf_path: str, use_easyocr: bool = False) -> str:
    """Extract text from PDF file - tries text extraction first, then OCR."""
    text = ""
    
    print(f"  DEBUG: PDFPLUMBER_AVAILABLE={PDFPLUMBER_AVAILABLE}, PYPDF2_AVAILABLE={PYPDF2_AVAILABLE}, PDF2IMAGE_AVAILABLE={PDF2IMAGE_AVAILABLE}")
    
    # Priority 1: Try to extract text directly from PDF (for searchable PDFs)
    if PDFPLUMBER_AVAILABLE:
        print("  ✓ pdfplumber is available, attempting extraction...")
        try:
            print("  Trying pdfplumber for direct text extraction...")
            print(f"    Opening PDF: {pdf_path}")
            with pdfplumber.open(pdf_path) as pdf:
                print(f"    PDF opened successfully. Total pages: {len(pdf.pages)}")
                all_text_parts = []
                all_table_text = []
                
                for page_num, page in enumerate(pdf.pages[:5]):  # First 5 pages
                    print(f"    Processing page {page_num+1}...")
                    # Extract regular text
                    page_text = page.extract_text()
                    if page_text:
                        all_text_parts.append(page_text)
                        print(f"    Page {page_num+1} text: {len(page_text)} chars")
                        # Show first 200 chars as sample
                        if len(page_text) > 0:
                            sample = page_text[:200].replace('\n', ' ')
                            print(f"      Sample: {sample}...")
                    else:
                        print(f"    Page {page_num+1}: No text extracted")
                    
                    # Also try to extract from tables (lab reports often use tables)
                    try:
                        tables = page.extract_tables()
                        if tables:
                            print(f"    Page {page_num+1} has {len(tables)} table(s)")
                            for table_idx, table in enumerate(tables):
                                table_text = ""
                                for row in table:
                                    if row:
                                        row_text = " ".join([str(cell) if cell else "" for cell in row])
                                        table_text += row_text + "\n"
                                if table_text.strip():
                                    all_table_text.append(table_text)
                                    print(f"      Table {table_idx+1}: {len(table_text)} chars")
                                    # Show first 200 chars of table
                                    sample = table_text[:200].replace('\n', ' ')
                                    print(f"        Sample: {sample}...")
                        else:
                            print(f"    Page {page_num+1}: No tables found")
                    except Exception as e:
                        print(f"    Page {page_num+1}: Error extracting tables: {e}")
                
                # Combine text and table text
                text = "\n\n".join(all_text_parts + all_table_text)
                
                if text and len(text.strip()) > 10:  # Lowered threshold
                    print(f"  ✓ Successfully extracted {len(text)} chars using pdfplumber (searchable PDF)")
                    # Show sample of extracted text for debugging
                    sample = text[:800].replace('\n', ' ')
                    print(f"  Text sample: {sample}...")
                    return text
                else:
                    print(f"  pdfplumber extracted only {len(text)} chars (too short)")
        except Exception as e:
            import traceback
            print(f"  ✗ pdfplumber failed: {e}")
            print(f"  Traceback: {traceback.format_exc()}")
    else:
        print("  ✗ pdfplumber is NOT available")
    
    if PYPDF2_AVAILABLE:
        print("  ✓ PyPDF2 is available, attempting extraction...")
        try:
            print("  Trying PyPDF2 for direct text extraction...")
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                print(f"  PDF has {len(pdf_reader.pages)} pages")
                all_text_parts = []
                for page_num in range(min(5, len(pdf_reader.pages))):  # First 5 pages
                    page = pdf_reader.pages[page_num]
                    page_text = page.extract_text()
                    if page_text:
                        all_text_parts.append(page_text)
                        print(f"    Page {page_num+1}: {len(page_text)} chars")
                text = "\n\n".join(all_text_parts)
                if text and len(text.strip()) > 10:  # Lowered threshold
                    print(f"  ✓ Successfully extracted {len(text)} chars using PyPDF2 (searchable PDF)")
                    # Show sample of extracted text for debugging
                    sample = text[:500].replace('\n', ' ')
                    print(f"  Text sample: {sample}...")
                    return text
                else:
                    print(f"  PyPDF2 extracted only {len(text)} chars (too short)")
        except Exception as e:
            import traceback
            print(f"  ✗ PyPDF2 failed: {e}")
            print(f"  Traceback: {traceback.format_exc()}")
    else:
        print("  ✗ PyPDF2 is NOT available")
    
    # Priority 2: Fall back to OCR (image-based extraction)
    if not text or len(text.strip()) < 10:
        print("  PDF text extraction failed or too short, trying OCR...")
    else:
        print(f"  ✓ Successfully extracted {len(text)} chars from PDF, returning text")
        return text
    images = pdf_to_images(pdf_path)
    if not images:
        print("  ✗ Could not convert PDF to images")
        return text if text else ""
    
    # Limit to first 2 pages for faster processing
    all_text = []
    for img in images[:2]:  # Process max 2 pages
        if use_easyocr and EASYOCR_AVAILABLE:
            text = extract_text_with_easyocr(img)
        else:
            text = extract_text_with_pytesseract(img)
        if text.strip():  # Only add non-empty text
            all_text.append(text)
    
    ocr_text = "\n\n".join(all_text)
    if ocr_text:
        print(f"  ✓ Extracted {len(ocr_text)} chars using OCR")
        return ocr_text
    
    return text if text else ""

def extract_lab_values_from_text(text: str, lab_ranges: Dict) -> Dict[str, str]:
    """Extract lab values from OCR text using regex patterns."""
    if not text or len(text.strip()) < 5:
        print("  ⚠ Text is too short or empty for extraction")
        return {}
    
    report_data = {}
    text_upper = text.upper()
    
    print(f"  Searching for lab values in {len(text)} characters of text...")
    
    # Enhanced patterns for each test - more flexible matching
    # Added more patterns to handle common report formats
    patterns = {
        "FBS": [
            r"F\.?B\.?S[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",  # "F.B.S" or "FBS"
            r"FBS[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",
            r"FASTING.*?BLOOD.*?SUGAR[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",
            r"GLUCOSE.*?FASTING[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",
            r"FBG[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",
            r"FASTING.*?BLOOD.*?GLUCOSE[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",
            r"FBS[:\s]*([\d,]+\.?\d*)",  # Handles values with commas like "1,00"
            r"F\.?B\.?S[:\s]*([\d.]+)",  # "F.B.S" without unit
            r"FBS[:\s]*([\d.]+)",  # Without unit
            r"FASTING.*?GLUCOSE[:\s]*([\d.]+)",
            r"\bFBS\b[:\s]*([\d.]+)",  # Word boundary for exact match
        ],
        "CHOLESTEROL": [
            r"CHOLESTEROL[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",
            r"TOTAL.*?CHOLESTEROL[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",
            r"TC[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",
            r"T\.?C\.?[:\s]*([\d.]+)\s*(MG/DL|MG%|MG|mg/dl|mg%)",  # "T.C." format
            r"CHOLESTEROL[:\s]*([\d,]+\.?\d*)",  # Handles values with commas
            r"CHOLESTEROL[:\s]*([\d.]+)",  # Without unit
            r"TOTAL.*?CHOL[:\s]*([\d.]+)",
            r"\bCHOLESTEROL\b[:\s]*([\d.]+)",  # Word boundary
            r"TC[:\s]*([\d.]+)",  # TC without unit
        ],
        "WBC": [
            r"WBC.*?COUNT[:\s]*([\d.]+)\s*(10\^?3/μL|10\*3/μL|10\^?3/UL|10\*3/UL|K/UL|10\^3)",  # "WBC Count: 8.26 10³/μL"
            r"WBC.*?COUNT[:\s]*([\d.]+)\s*10",  # "WBC Count: 8.26 10"
            r"TOTAL.*?W\.?B\.?C\.?.*?COUNT[:\s]*([\d,]+\.?\d*)",  # "Total W.B.C. Count: 6,400" or "Total WBC Count 6400"
            r"TOTAL.*?WBC.*?COUNT[:\s]*([\d,]+\.?\d*)",  # "Total WBC Count: 6400"
            r"W\.?B\.?C\.?.*?COUNT[:\s]*([\d,]+\.?\d*)",  # "W.B.C. Count: 6,400" or "WBC Count: 6400"
            r"TOTAL.*?W\.?B\.?C[:\s]*([\d,]+\.?\d*)",  # "Total W.B.C: 6400"
            r"WBC[:\s]*([\d,]+\.?\d*)\s*(CELLS/MCL|CELLS/UL|K/UL|/MCL|cells/mcl|cells/ul|PER CUMM|/CUMM|PER CU\.?MM)",
            r"WBC[:\s]*([\d,]+\.?\d*)",  # Handles values like 6400 or 6,400
            r"\bWBC\b[:\s]*([\d,]+\.?\d*)",  # Word boundary - exact match
            r"WBC[:\s]*([\d]+)",  # Simple digits only
            r"WBC\s+([\d,]+)",  # Space after WBC
            r"WBC\s*:\s*([\d,]+)",  # Colon format
            r"WBC\s*-\s*([\d,]+)",  # Dash format
            r"WBC[:\s]*([\d.]+)\s*(CELLS/MCL|CELLS/UL|K/UL|/MCL|cells/mcl|cells/ul)",
            r"WHITE.*?BLOOD.*?CELL[:\s]*([\d,]+\.?\d*)\s*(CELLS/MCL|CELLS/UL|K/UL|/MCL|cells/mcl|cells/ul)",
            r"LEUKOCYTE[:\s]*([\d,]+\.?\d*)\s*(CELLS/MCL|CELLS/UL|K/UL|/MCL|cells/mcl|cells/ul)",
            r"WHITE.*?CELL.*?COUNT[:\s]*([\d,]+\.?\d*)",
        ],
        "HEMOGLOBIN": [
            r"HEMOGLOBIN[:\s]*([\d.]+)\s*(G/DL|GM/DL|GM%|GM|g/dl|gm/dl|gm%)",  # "Hemoglobin: 15.6 g/dL" (simple format first)
            r"HEMOGLOBIN\s*\(.*?HB.*?\)[:\s]*([H L])?\s*([\d.]+)\s*(G/DL|GM/DL|GM%|GM|g/dl|gm/dl|gm%)",  # "Hemoglobin (HB), EDTA Blood L 11.4 g/dL"
            r"HAEMOGLOBIN\s*\(.*?HB.*?\)[:\s]*([H L])?\s*([\d.]+)\s*(G/DL|GM/DL|GM%|GM|g/dl|gm/dl|gm%)",  # British spelling with (HB)
            r"HAEMOGLOBIN[:\s]*([\d.]+)\s*(G/DL|GM/DL|GM%|GM|g/dl|gm/dl|gm%)",  # British spelling "Haemoglobin"
            r"HB[:\s]*([H L])?\s*([\d.]+)\s*(G/DL|GM/DL|GM%|GM|g/dl|gm/dl|gm%)",  # "HB L 11.4"
            r"HGB[:\s]*([\d.]+)\s*(G/DL|GM/DL|GM%|GM|g/dl|gm/dl|gm%)",
            r"H\.?B\.?[:\s]*([\d.]+)\s*(GM/DL|GM|gm/dl|gm)",  # "H.B." or "HB" with gm/dl
            r"HEMOGLOBIN.*?\(.*?HB.*?\)[:\s]*([H L])?\s*([\d.]+)",  # Without unit but with (HB)
            r"HAEMOGLOBIN[:\s]*([\d.]+)",  # Without unit (British)
            r"HEMOGLOBIN[:\s]*([\d.]+)",  # Without unit (American)
            r"HB[:\s]*([H L])?\s*([\d.]+)",  # Short form "HB L 11.4" or "HB 11.4"
            r"H\.?B\.?[:\s]*([\d.]+)",  # "H.B." format
        ],
        "SGOT": [
            r"S\.?G\.?O\.?T[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",  # "S.G.O.T" format
            r"SGOT[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",
            r"AST[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",
            r"A\.?S\.?T\.?[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",  # "A.S.T" format
            r"ASPARTATE.*?TRANSAMINASE[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",
            r"SGOT[:\s]*([\d.]+)",  # Without unit
            r"S\.?G\.?O\.?T[:\s]*([\d.]+)",  # "S.G.O.T" without unit
            r"AST[:\s]*([\d.]+)",  # Without unit
        ],
        "SGPT": [
            r"S\.?G\.?P\.?T[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",  # "S.G.P.T" format
            r"SGPT[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",
            r"ALT[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",
            r"A\.?L\.?T\.?[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",  # "A.L.T" format
            r"ALANINE.*?TRANSAMINASE[:\s]*([\d.]+)\s*(U/L|IU/L|u/l|iu/l)",
            r"SGPT[:\s]*([\d.]+)",  # Without unit
            r"S\.?G\.?P\.?T[:\s]*([\d.]+)",  # "S.G.P.T" without unit
            r"ALT[:\s]*([\d.]+)",  # Without unit
        ],
        # Complete Blood Count (CBC) parameters
        "RBC": [
            r"RED\s+CELL\s+COUNT[:\s]*([\d.]+)\s*-\s*([H L])",  # "Red cell count: 5.9 - H"
            r"RED\s+CELL\s+COUNT[:\s]*([\d.]+)\s*(10\^?6/μL|10\*6/μL|10\^?6/UL|10\*6/UL|MILLION/μL)",  # "Red cell count: 5.9 10⁶/μL"
            r"RED\s+CELL\s+COUNT[:\s]*([\d.]+)",  # "Red cell count: 5.9"
            r"RED\s+BLOOD\s+CELLS[:\s]*([H L])?\s*([\d.]+)",  # "Red Blood Cells H 6.00"
            r"RED\s+BLOOD\s+CELL\s+COUNT[:\s]*([\d.]+)",  # "Red Blood Cell Count: 5.9"
            r"TOTAL.*?R\.?B\.?C\.?.*?COUNT[:\s]*([\d.]+)",  # "Total R.B.C. Count: 5.02"
            r"R\.?B\.?C\.?.*?COUNT[:\s]*([\d.]+)",  # "R.B.C. Count: 5.02" or "R.B.C. Count 5.02"
            r"TOTAL.*?RBC.*?COUNT[:\s]*([\d.]+)",  # "Total RBC Count"
            r"RBC[:\s]*([H L])?\s*([\d.]+)\s*(MILL/CUMM|MILLION/CUMM|MILL/CMM|mill/cumm|10\^12)",  # "RBC H 6.00 10^12"
            r"RBC[:\s]*([H L])?\s*([\d.]+)",  # "RBC H 6.00" or "RBC 6.00"
            r"R\.?B\.?C\s+([H L])?\s*([\d.]+)",  # "R.B.C H 6.00" format
        ],
        "RDW": [
            r"RDW\s*-\s*CV[:\s]*([\d.]+)",  # "RDW-CV: 13.2" (highest priority - most common format)
            r"RDW\s+CV[:\s]*([\d.]+)",  # "RDW CV: 13.2"
            r"RED\s+CELL\s+DISTRIBUTION\s+WIDTH\s+CV[:\s]*([H L])?\s*([\d.]+)",  # "Red Cell Distribution Width CV H 16.10"
            r"RED\s+CELL\s+DISTRIBUTION\s+WIDTH\s+SD[:\s]*([H L])?\s*([\d.]+)",  # "Red Cell Distribution Width SD L 32.90"
            r"RDW\s+CV[:\s]*([H L])?\s*([\d.]+)",  # "RDW CV H 16.10"
            r"RDW\s+SD[:\s]*([H L])?\s*([\d.]+)",  # "RDW SD L 32.90"
            r"RDW[:\s]*([H L])?\s*([\d.]+)\s*(%|PERCENT|percent)",  # "RDW H 14.7 %"
            r"RDW\s+([H L])?\s*([\d.]+)",  # "RDW H 14.7" format (space, no colon)
            r"RED.*?CELL.*?DISTRIBUTION.*?WIDTH[:\s]*([H L])?\s*([\d.]+)\s*(%|PERCENT|percent)",
            r"RDW[:\s]*([\d.]+)",  # Without unit or flags
        ],
        "PLATELET": [
            # Pattern 1: "Platelet Count: 402 10³/μL" (with unit in 10^3 format) - HIGHEST PRIORITY
            r"PLATELET.*?COUNT[:\s]*([\d.]+)\s*(10\^?3/μL|10\*3/μL|10\^?3/UL|10\*3/UL|10\^3)",  # "Platelet Count: 402 10³/μL"
            # Pattern 2: "Platelet Count 225 150 - 450 10^3/ul" (with reference range and unit)
            r"PLATELET.*?COUNT[:\s]*([\d,]+\.?\d*)\s+[\d\s\-]+\s*(10\^?3/[ULμμ]|10\*3/[ULμμ]|K/[ULμμ]|10\^?3/ul|10\^?3/μl|10\*3/ul|k/ul)",  # "Platelet Count 225 150 - 450 10^3/ul"
            # Pattern 3: "Platelet Count 225 10^3/ul" (value directly followed by unit)
            r"PLATELET.*?COUNT[:\s]*([\d,]+\.?\d*)\s+(10\^?3/[ULμμ]|10\*3/[ULμμ]|K/[ULμμ]|10\^?3/ul|10\^?3/μl|10\*3/ul|k/ul)",  # "Platelet Count 225 10^3/ul"
            # Pattern 3: "PLT 225 150 - 450 10^3/ul" (short form with reference range)
            r"PLT[:\s]*([\d,]+\.?\d*)\s+[\d\s\-]+\s*(10\^?3/[ULμμ]|10\*3/[ULμμ]|K/[ULμμ]|10\^?3/ul|10\^?3/μl|10\*3/ul|k/ul)",  # "PLT 225 150 - 450 10^3/ul"
            # Pattern 4: "PLT 225 10^3/ul" (short form with unit)
            r"PLT[:\s]*([\d,]+\.?\d*)\s+(10\^?3/[ULμμ]|10\*3/[ULμμ]|K/[ULμμ]|10\^?3/ul|10\^?3/μl|10\*3/ul|k/ul)",  # "PLT 225 10^3/ul"
            # Pattern 5: "Platelet 225 150 - 450 10^3/ul" (without "Count", with reference range)
            r"PLATELET[:\s]+([\d,]+\.?\d*)\s+[\d\s\-]+\s*(10\^?3/[ULμμ]|10\*3/[ULμμ]|K/[ULμμ]|10\^?3/ul|10\^?3/μl|10\*3/ul|k/ul)",  # "Platelet 225 150 - 450 10^3/ul"
            # Pattern 6: "Platelet 225 10^3/ul" (without "Count")
            r"PLATELET[:\s]+([\d,]+\.?\d*)\s+(10\^?3/[ULμμ]|10\*3/[ULμμ]|K/[ULμμ]|10\^?3/ul|10\^?3/μl|10\*3/ul|k/ul)",  # "Platelet 225 10^3/ul"
            # Pattern 7: "Platelet Count: 120000" (standard format - check for unit nearby first)
            r"PLATELET.*?COUNT[:\s]*([\d,]+\.?\d*)",  # "Platelet Count: 120000"
            # Pattern 8: "PLATELET COUNT 120000" (with space - check for unit nearby first)
            r"PLATELET\s+COUNT[:\s]*([\d,]+\.?\d*)",  # "Platelet Count 120000"
            # Pattern 9: "PLT 225" (short form without unit - check for unit nearby first)
            r"PLT[:\s]*([\d,]+\.?\d*)",  # Short form
            # Pattern 10: "Platelet 225 per cu.mm" (with explicit unit)
            r"PLATELET[:\s]*([\d,]+\.?\d*)\s+(PER CU\.?MM|PER CUMM|PER CU\.MM|per cu\.?mm\.?)",
            # Pattern 11: "PLT 225 per cu.mm" (short form with explicit unit)
            r"PLT[:\s]*([\d,]+\.?\d*)\s+(PER CU\.?MM|PER CUMM|per cu\.?mm\.?)",
            # Pattern 12: "Platelet 225" (without unit - last resort)
            r"PLATELET[:\s]*([\d,]+\.?\d*)",  # Without unit
        ],
    }
    
    for test_name, test_patterns in patterns.items():
        if test_name in report_data:
            continue
        
        print(f"    Looking for {test_name}...")
        for pattern_idx, pattern in enumerate(test_patterns):
            matches = list(re.finditer(pattern, text_upper, re.IGNORECASE | re.MULTILINE))
            if matches:
                print(f"      Pattern {pattern_idx+1} found {len(matches)} match(es)")
            for match in matches:
                # For patterns without explicit unit capture (patterns 7, 8, 9, 12), 
                # check if there's a unit pattern in the surrounding text
                if test_name == "PLATELET" and pattern_idx in [6, 7, 8, 11]:  # Patterns 7, 8, 9, 12 (0-indexed: 6, 7, 8, 11)
                    # Check if there's a "10^3" or "K/" unit pattern near this match
                    match_start = match.start()
                    match_end = match.end()
                    # Look at 100 characters after the match for unit patterns (to catch reference ranges like "225 150 - 450 10^3/ul")
                    context_text = text_upper[max(0, match_start):min(len(text_upper), match_end + 100)]
                    # Also check the full line for better matching
                    line_start = text_upper.rfind('\n', 0, match_start)
                    line_end = text_upper.find('\n', match_end)
                    if line_end == -1:
                        line_end = len(text_upper)
                    full_line = text_upper[max(0, line_start):line_end]
                    
                    # Check both context and full line for unit patterns
                    if re.search(r'10\^?3/[ULμμ]|10\*3/[ULμμ]|K/[ULμμ]|10\^?3/ul|10\*3/ul|k/ul', context_text + full_line, re.IGNORECASE):
                        # There's a unit pattern nearby, skip this match and try next pattern
                        print(f"      Pattern {pattern_idx+1} matched but unit pattern found nearby, skipping...")
                        continue
                try:
                    # Handle patterns that may have H/L flags before the value
                    # Some patterns: group(1)=H/L flag, group(2)=value
                    # Other patterns: group(1)=value
                    groups = match.groups()
                    value = None
                    
                    # Check if first group is H/L flag (pattern with 2+ groups where first is H/L)
                    # Special handling for "Red cell count: 5.9 - H" format (value - H/L)
                    if len(groups) >= 2:
                        first_group = str(groups[0]).strip().upper() if groups[0] else ''
                        second_group = str(groups[1]).strip().upper() if len(groups) > 1 and groups[1] else ''
                        
                        # Check if pattern is "value - H/L" format (e.g., "5.9 - H")
                        if second_group in ['H', 'L'] and first_group.replace('.', '').replace(',', '').isdigit():
                            # Pattern: value - H/L (e.g., "5.9 - H")
                            value = str(groups[0]).strip()
                        elif first_group in ['H', 'L']:
                            # Pattern has H/L flag before value: H/L flag, value
                            if len(groups) >= 2 and groups[1]:
                                value = str(groups[1]).strip()
                            elif len(groups) >= 3 and groups[2]:
                                # Sometimes unit comes between H/L and value
                                value = str(groups[2]).strip()
                        else:
                            # First group is not H/L, so it might be the value
                            if first_group and first_group.replace('.', '').replace(',', '').isdigit():
                                value = str(groups[0]).strip()
                            elif len(groups) >= 2 and groups[1]:
                                # Try second group
                                if second_group.replace('.', '').replace(',', '').isdigit():
                                    value = second_group
                    elif len(groups) >= 1:
                        # Only one group - it's the value
                        value = str(groups[0]).strip() if groups[0] else None
                    
                    # Fallback: try all groups to find numeric value
                    if not value or not value.replace('.', '').replace(',', '').replace('-', '').isdigit():
                        for g in groups:
                            if g:
                                g_str = str(g).strip()
                                # Check if this group looks like a number (not H/L, not a unit)
                                if g_str not in ['H', 'L'] and (g_str.replace('.', '').replace(',', '').isdigit() or ('.' in g_str and g_str.replace('.', '').replace(',', '').isdigit())):
                                    value = g_str
                                    break
                    
                    # Final fallback to first group if value still not found
                    if not value:
                        value = str(match.group(1)).strip() if match.groups() else ''
                    
                    # Remove commas from value for parsing (e.g., "6,400" -> "6400")
                    value_clean = value.replace(',', '').replace(' ', '').strip()
                    
                    # Skip if value is empty or just H/L
                    if not value_clean or value_clean in ['H', 'L']:
                        continue
                    
                    # Check if value is reasonable (not too large/small)
                    try:
                        float_val = float(value_clean)
                        # Adjust validation per test type
                        if test_name == "WBC":
                            # WBC can be in 10^3/μL format (4-11) or cells/mcL format (4000-11000)
                            if float_val > 50:  # If > 50, likely in 10^3/μL format (valid: 4-11)
                                if float_val > 15:  # Too high even for 10^3/μL
                                    continue
                            elif float_val > 50000 or float_val < 0:  # WBC in cells/mcL can be 0-50000
                                continue
                        elif test_name == "PLATELET":
                            if float_val > 1000000 or float_val < 0:  # Platelets can be 0-1000000
                                continue
                        elif test_name == "RBC":
                            # RBC can be in 10^6/μL format (4.5-5.5) or old mill/cumm format
                            if float_val > 10 or float_val < 0:  # RBC typically 4.5-5.5 in 10^6/μL or 4.5-5.5 mill/cumm
                                continue
                        elif test_name == "RDW":
                            if float_val > 25 or float_val < 5:  # RDW typically 11.6-14%
                                continue
                        elif test_name in ["FBS", "CHOLESTEROL"]:
                            if float_val > 1000 or float_val < 0:
                                continue
                        elif test_name == "HEMOGLOBIN":
                            if float_val > 25 or float_val < 0:
                                continue
                        elif test_name in ["SGOT", "SGPT"]:
                            if float_val > 1000 or float_val < 0:
                                continue
                        else:
                            # Generic validation for other tests
                            if float_val > 10000 or float_val < 0:
                                continue
                    except:
                        continue
                    
                    # Extract unit if available
                    groups = match.groups()
                    unit = ''
                    
                    # For 2-group patterns: group(0) or group(1) = value, group(1) or group(2) = unit
                    # For 3-group patterns: group(0) = H/L flag, group(1) = value, group(2) = unit
                    if len(groups) >= 3:
                        # Pattern has 3+ groups: could be H/L flag, value, unit
                        # Check if first group is H/L flag
                        first_group = str(groups[0]).strip().upper() if groups[0] else ''
                        if first_group in ['H', 'L']:
                            # Pattern: H/L flag, value, unit
                            unit = groups[2] if groups[2] else ''
                        else:
                            # Pattern: value, something, unit (or value, unit, something)
                            # Try groups[2] first, then groups[1]
                            if groups[2] and any(c.isalpha() or c == '%' or '/' in c or '^' in c or '*' in c for c in str(groups[2])):
                                unit = groups[2]
                            elif groups[1] and any(c.isalpha() or c == '%' or '/' in c or '^' in c or '*' in c for c in str(groups[1])):
                                unit = groups[1]
                    elif len(groups) >= 2:
                        # 2-group pattern: usually value, unit
                        # Check if second group looks like a unit
                        if groups[1] and groups[1].strip() not in ['H', 'L', '']:
                            group1_str = str(groups[1]).strip()
                            # Check if it looks like a unit (has letters, %, /, ^, or *)
                            if any(c.isalpha() or c == '%' or '/' in group1_str or '^' in group1_str or '*' in group1_str for c in group1_str):
                                unit = groups[1]
                            # Also check if first group might be unit (less common)
                            elif groups[0] and any(c.isalpha() or c == '%' or '/' in str(groups[0]) or '^' in str(groups[0]) or '*' in str(groups[0]) for c in str(groups[0])):
                                # First group is unit, second is value (unlikely but possible)
                                unit = groups[0]
                    
                    if not unit:
                        unit = lab_ranges.get(test_name, {}).get('unit', '')
                    
                    # Normalize unit and handle unit conversions
                    unit_map = {
                        "MG/DL": "mg/dL", "MG%": "mg/dL", "MG": "mg/dL",
                        "CELLS/MCL": "cells/mcL", "CELLS/UL": "cells/mcL", "/MCL": "cells/mcL",
                        "G/DL": "g/dL", "GM%": "g/dL", "GM": "g/dL", "GM/DL": "g/dL", "gm/dl": "g/dL",
                        "U/L": "U/L", "IU/L": "U/L",
                        "MILL/CUMM": "mill/cumm", "MILLION/CUMM": "mill/cumm",
                        "%": "%", "PERCENT": "%",
                        "PER CU.MM.": "per cu.mm.", "PER CUMM": "per cu.mm.", "PER CU.MM": "per cu.mm.", "per cu.mm.": "per cu.mm.",
                        "10^3/μL": "cells/mcL", "10*3/μL": "cells/mcL", "10^3/UL": "cells/mcL", "10*3/UL": "cells/mcL",
                        "10^6/μL": "mill/cumm", "10*6/μL": "mill/cumm", "10^6/UL": "mill/cumm", "10*6/UL": "mill/cumm",
                        "MILLION/μL": "mill/cumm", "MILLION/UL": "mill/cumm"
                    }
                    
                    # Check for 10^3/ul or K/ul units (common for platelets/WBC - means multiply by 1000)
                    # Also check for 10^6/ul units (common for RBC - means multiply by 1,000,000)
                    unit_upper = unit.upper().strip()
                    needs_multiply = False
                    multiply_factor = 1
                    
                    # Check if unit contains 10^3 or 10*3 patterns (even if not explicitly captured)
                    context_after = text_upper[match.end():match.end()+50]  # Check 50 chars after match
                    has_10_3 = re.search(r'10\^?3[/μμUL]|10\*3[/μμUL]', context_after, re.IGNORECASE)
                    has_10_6 = re.search(r'10\^?6[/μμUL]|10\*6[/μμUL]', context_after, re.IGNORECASE)
                    
                    if unit_upper:
                        if "10^3" in unit_upper or "10*3" in unit_upper or (unit_upper.startswith("K/") and test_name in ["PLATELET", "WBC"]):
                            needs_multiply = True
                            multiply_factor = 1000
                            if test_name == "PLATELET":
                                unit_normalized = "per cu.mm."
                            elif test_name == "WBC":
                                unit_normalized = "cells/mcL"
                        elif "10^6" in unit_upper or "10*6" in unit_upper or "MILLION" in unit_upper:
                            needs_multiply = True
                            multiply_factor = 1000000
                            if test_name == "RBC":
                                unit_normalized = "mill/cumm"
                        else:
                            unit_normalized = unit_map.get(unit_upper, lab_ranges.get(test_name, {}).get('unit', ''))
                    elif has_10_3 and test_name in ["WBC", "PLATELET"]:
                        # Unit pattern found in context but not captured
                        needs_multiply = True
                        multiply_factor = 1000
                        if test_name == "PLATELET":
                            unit_normalized = "per cu.mm."
                        elif test_name == "WBC":
                            unit_normalized = "cells/mcL"
                        print(f"      Found 10^3 unit pattern in context for {test_name}")
                    elif has_10_6 and test_name == "RBC":
                        # Unit pattern found in context but not captured
                        needs_multiply = True
                        multiply_factor = 1000000
                        unit_normalized = "mill/cumm"
                        print(f"      Found 10^6 unit pattern in context for {test_name}")
                    else:
                        unit_normalized = unit_map.get(unit_upper, lab_ranges.get(test_name, {}).get('unit', ''))
                    
                    # Convert value if needed (multiply by 1000 for 10^3/ul units, 1000000 for 10^6/ul)
                    if needs_multiply and float_val:
                        try:
                            float_val = float(value_clean) * multiply_factor
                            value_clean = str(int(float_val)) if float_val.is_integer() else str(float_val)
                            print(f"      Unit conversion: {value_clean} {unit_upper or 'from context'} -> {value_clean} {unit_normalized}")
                        except Exception as e:
                            print(f"      Unit conversion error: {e}")
                            pass
                    
                    # Use cleaned value (without commas)
                    report_data[test_name] = f"{value_clean} {unit_normalized}".strip()
                    matched_text = match.group(0)[:100].replace('\n', ' ')
                    print(f"  ✓ Extracted {test_name}: {report_data[test_name]} (from: '{matched_text}')")
                    found_match = True
                    break  # Use first match found
                except Exception as e:
                    print(f"      Error parsing match: {e}")
                    continue  # Skip this match if parsing fails
            
            if test_name in report_data:
                break
    
        if test_name not in report_data:
            print(f"    ✗ No match found for {test_name}")
    
    print(f"  Extraction complete: Found {len(report_data)} out of {len(patterns)} test types")
    return report_data

def extract_from_filename(file_path: str, lab_ranges: Dict) -> Dict[str, str]:
    """Extract lab values from filename patterns as fallback."""
    filename = os.path.basename(file_path).upper()
    report_data = {}
    
    # Try to find patterns in filename
    for test_name, ranges in lab_ranges.items():
        patterns = [
            rf"{test_name}[:\s]*([\d.]+)",
            rf"{test_name}.*?([\d.]+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, filename)
            if match:
                try:
                    value = float(match.group(1))
                    if 0 < value < 100000:  # Reasonable range
                        unit = ranges.get('unit', '')
                        report_data[test_name] = f"{value:.1f} {unit}"
                        break
                except:
                    continue
    
    return report_data

def process_uploaded_file(file_path: str, lab_ranges: Dict) -> Tuple[str, Dict[str, str]]:
    """Process uploaded file (PDF or image) and extract lab values."""
    file_ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    print(f"  Processing file: {os.path.basename(file_path)} (type: {file_ext})")
    
    # Extract text
    if file_ext == '.pdf':
        print(f"  Extracting text from PDF...")
        text = extract_text_from_pdf(file_path, use_easyocr=False)
        print(f"  Extracted {len(text)} characters from PDF")
    elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
        print(f"  Extracting text from image...")
        text = extract_text_from_image(file_path, use_easyocr=False)
        print(f"  Extracted {len(text)} characters from image")
    else:
        print(f"  Unsupported file type: {file_ext}")
        # Try filename-based extraction as fallback
        report_data = extract_from_filename(file_path, lab_ranges)
        if report_data:
            formatted_text = f"Patient Report - Date: 2024-10-29.\nExtracted from filename: {os.path.basename(file_path)}"
            return formatted_text, report_data
        return "", {}
    
    # Show a preview of extracted text for debugging
    if text:
        preview = text[:300].replace('\n', ' ').strip()
        print(f"  Text preview: {preview}...")
    
    # Extract lab values from text
    print(f"  Extracting lab values from OCR text...")
    report_data = extract_lab_values_from_text(text, lab_ranges)
    
    # If no values found in text, try filename
    if not report_data:
        print(f"  No values found in OCR text, trying filename...")
        report_data = extract_from_filename(file_path, lab_ranges)
        if report_data:
            text = f"Extracted from filename: {os.path.basename(file_path)}"
    
    if not report_data:
        print("  ✗ No lab values extracted from file")
        if text:
            print(f"  Available text for debugging: {text[:500]}")
        return "", {}
    
    print(f"  ✓ Successfully extracted {len(report_data)} lab values!")
    
    # Format OCR text for downstream processing
    formatted_text = f"Patient Report - Date: 2024-10-29.\n"
    if text and len(text) > 10:
        formatted_text += text[:1000]  # Limit length
        if len(text) > 1000:
            formatted_text += "...\n[Text truncated]"
    else:
        formatted_text += f"File: {os.path.basename(file_path)}\n"
    
    return formatted_text, report_data

