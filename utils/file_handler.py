"""
File handling utilities for extracting text from various file formats.
Supports PDF, DOCX, and TXT files with error handling.
"""

import os
import mimetypes
from PyPDF2 import PdfReader
from docx import Document
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FileHandler:
    """Handle file uploads and text extraction"""
    
    # Maximum file size (20MB)
    MAX_FILE_SIZE = 20 * 1024 * 1024
    
    # Allowed file extensions
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'doc'}
    
    @staticmethod
    def allowed_file(filename):
        """Check if file extension is allowed"""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in FileHandler.ALLOWED_EXTENSIONS
    
    @staticmethod
    def validate_file(filepath):
        """Validate file size and existence"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        
        file_size = os.path.getsize(filepath)
        if file_size > FileHandler.MAX_FILE_SIZE:
            raise ValueError(f"File size exceeds maximum limit of 20MB")
        
        if file_size == 0:
            raise ValueError("File is empty")
        
        return True
    
    @staticmethod
    def extract_text_from_pdf(filepath):
        """Extract text from PDF file"""
        try:
            text = ""
            with open(filepath, 'rb') as file:
                pdf_reader = PdfReader(file)
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
            if not text.strip():
                raise ValueError("No text could be extracted from PDF")
            
            logger.info(f"Successfully extracted text from PDF: {len(text)} characters")
            return text
        
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise
    
    @staticmethod
    def extract_text_from_docx(filepath):
        """Extract text from DOCX file"""
        try:
            doc = Document(filepath)
            text = ""
            
            # Extract text from paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text += para.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text += cell.text + " "
                    text += "\n"
            
            if not text.strip():
                raise ValueError("No text could be extracted from DOCX")
            
            logger.info(f"Successfully extracted text from DOCX: {len(text)} characters")
            return text
        
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {str(e)}")
            raise
    
    @staticmethod
    def extract_text_from_txt(filepath):
        """Extract text from TXT file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                text = file.read()
            
            if not text.strip():
                raise ValueError("Text file is empty")
            
            logger.info(f"Successfully extracted text from TXT: {len(text)} characters")
            return text
        
        except UnicodeDecodeError:
            # Try different encoding
            try:
                with open(filepath, 'r', encoding='latin-1') as file:
                    text = file.read()
                return text
            except Exception as e:
                logger.error(f"Error reading TXT file with different encodings: {str(e)}")
                raise
        
        except Exception as e:
            logger.error(f"Error extracting text from TXT: {str(e)}")
            raise
    
    @staticmethod
    def extract_text(filepath, file_type=None):
        """Main method to extract text from any supported file type"""
        # Validate file first
        FileHandler.validate_file(filepath)
        
        # Determine file type if not provided
        if not file_type:
            file_type = filepath.rsplit('.', 1)[1].lower()
        
        # Extract based on file type
        if file_type == 'pdf':
            return FileHandler.extract_text_from_pdf(filepath)
        elif file_type in ['docx', 'doc']:
            return FileHandler.extract_text_from_docx(filepath)
        elif file_type == 'txt':
            return FileHandler.extract_text_from_txt(filepath)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    @staticmethod
    def get_file_info(filepath):
        """Get file information"""
        file_size = os.path.getsize(filepath)
        filename = os.path.basename(filepath)
        file_type = filename.rsplit('.', 1)[1].lower()
        
        return {
            'filename': filename,
            'file_type': file_type,
            'file_size': file_size,
            'file_size_mb': round(file_size / (1024 * 1024), 2)
        }


def save_uploaded_file(file, upload_folder):
    """Save uploaded file to the upload folder"""
    try:
        if not file or file.filename == '':
            raise ValueError("No file selected")
        
        if not FileHandler.allowed_file(file.filename):
            raise ValueError(f"File type not allowed. Allowed: {', '.join(FileHandler.ALLOWED_EXTENSIONS)}")
        
        # Create upload folder if it doesn't exist
        os.makedirs(upload_folder, exist_ok=True)
        
        # Generate safe filename
        from werkzeug.utils import secure_filename
        filename = secure_filename(file.filename)
        
        # Add timestamp to filename to avoid conflicts
        import time
        filename = f"{int(time.time())}_{filename}"
        
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        
        logger.info(f"File saved successfully: {filepath}")
        return filepath
    
    except Exception as e:
        logger.error(f"Error saving file: {str(e)}")
        raise