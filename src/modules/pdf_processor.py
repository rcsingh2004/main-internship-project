import PyPDF2
import io
from typing import Optional

class PDFProcessor:
    """Handles PDF text extraction and processing."""
    
    def __init__(self):
        self.supported_formats = ['.pdf']
    
    def extract_text(self, pdf_file) -> str:
        """
        Extract text from uploaded PDF file.
        
        Args:
            pdf_file: Streamlit uploaded file object
            
        Returns:
            str: Extracted text content
        """
        try:
            # Read the PDF file
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract text from all pages
            text_content = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text_content += page.extract_text() + "\n"
            
            # Clean up the text
            text_content = self._clean_text(text_content)
            
            return text_content
            
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and format extracted text.
        
        Args:
            text: Raw extracted text
            
        Returns:
            str: Cleaned text
        """
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Remove special characters that might cause issues
        text = text.replace('\x00', '')
        
        return text.strip()
    
    def get_page_count(self, pdf_file) -> int:
        """
        Get the number of pages in the PDF.
        
        Args:
            pdf_file: Streamlit uploaded file object
            
        Returns:
            int: Number of pages
        """
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            return len(pdf_reader.pages)
        except Exception as e:
            raise Exception(f"Error getting page count: {str(e)}")
    
    def extract_metadata(self, pdf_file) -> dict:
        """
        Extract metadata from PDF.
        
        Args:
            pdf_file: Streamlit uploaded file object
            
        Returns:
            dict: PDF metadata
        """
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            metadata = pdf_reader.metadata
            
            return {
                'title': metadata.get('/Title', 'Unknown'),
                'author': metadata.get('/Author', 'Unknown'),
                'subject': metadata.get('/Subject', 'Unknown'),
                'creator': metadata.get('/Creator', 'Unknown'),
                'producer': metadata.get('/Producer', 'Unknown'),
                'creation_date': metadata.get('/CreationDate', 'Unknown'),
                'modification_date': metadata.get('/ModDate', 'Unknown'),
                'page_count': len(pdf_reader.pages)
            }
        except Exception as e:
            return {'error': f"Error extracting metadata: {str(e)}"}
