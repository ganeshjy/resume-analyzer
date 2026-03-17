import PyPDF2
import pdfplumber
from docx import Document
import re
from pathlib import Path
from typing import Dict, Any

class ResumeParser:
    """Extract text and structured information from resumes"""
    
    def __init__(self):
        self.email_pattern = r'\b[\w\.-]+@[\w\.-]+\.\w+\b'
        self.phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    
    def extract_text_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF files"""
        text = ""
        try:
            # Using pdfplumber for better text extraction
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # Fallback to PyPDF2 if pdfplumber fails
            if not text.strip():
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
        except Exception as e:
            print(f"Error extracting PDF: {e}")
        return text.strip()
    
    def extract_text_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX files"""
        try:
            doc = Document(file_path)
            return "\n".join([para.text for para in doc.paragraphs]).strip()
        except Exception as e:
            print(f"Error extracting DOCX: {e}")
            return ""
    
    def extract_contact_info(self, text: str) -> Dict[str, str]:
        """Extract email and phone from text"""
        emails = re.findall(self.email_pattern, text)
        phones = re.findall(self.phone_pattern, text)
        
        return {
            "email": emails[0] if emails else None,
            "phone": phones[0] if phones else None
        }
    
    def parse_resume(self, file_path: Path) -> Dict[str, Any]:
        """Main method to parse resume and extract all information"""
        file_extension = file_path.suffix.lower()
        
        # Extract text based on file type
        if file_extension == '.pdf':
            text = self.extract_text_from_pdf(file_path)
        elif file_extension == '.docx':
            text = self.extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
        # Extract basic information
        contact = self.extract_contact_info(text)
        
        return {
            "filename": file_path.name,
            "text": text,
            "email": contact["email"],
            "phone": contact["phone"],
            "length": len(text)
        }