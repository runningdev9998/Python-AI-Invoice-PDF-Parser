"""
PDF Text Extraction Module
Handles text extraction from PDF files using multiple strategies.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional
import pdfplumber
import PyPDF2

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extract text from PDF files using pdfplumber and PyPDF2."""

    def __init__(self, pdf_path: str):
        """
        Initialize PDF extractor.

        Args:
            pdf_path: Path to the PDF file
        """
        self.pdf_path = Path(pdf_path)
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        self.text_content = []
        self.tables = []
        self.metadata = {}

    def extract_text_pdfplumber(self) -> List[str]:
        """
        Extract text using pdfplumber (preferred method).

        Returns:
            List of text content per page
        """
        text_pages = []
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                logger.info(f"Extracting text from {len(pdf.pages)} pages using pdfplumber")
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        text_pages.append(text)
                        logger.debug(f"Page {page_num}: Extracted {len(text)} characters")
                    else:
                        logger.warning(f"Page {page_num}: No text extracted")
                        text_pages.append("")
        except Exception as e:
            logger.error(f"pdfplumber extraction failed: {e}")
            raise

        return text_pages

    def extract_text_pypdf2(self) -> List[str]:
        """
        Extract text using PyPDF2 (fallback method).

        Returns:
            List of text content per page
        """
        text_pages = []
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                logger.info(f"Extracting text from {len(pdf_reader.pages)} pages using PyPDF2")

                for page_num, page in enumerate(pdf_reader.pages, 1):
                    text = page.extract_text()
                    if text:
                        text_pages.append(text)
                        logger.debug(f"Page {page_num}: Extracted {len(text)} characters")
                    else:
                        logger.warning(f"Page {page_num}: No text extracted")
                        text_pages.append("")

                # Extract metadata
                if pdf_reader.metadata:
                    self.metadata = {
                        'author': pdf_reader.metadata.get('/Author', ''),
                        'creator': pdf_reader.metadata.get('/Creator', ''),
                        'producer': pdf_reader.metadata.get('/Producer', ''),
                        'title': pdf_reader.metadata.get('/Title', ''),
                    }
        except Exception as e:
            logger.error(f"PyPDF2 extraction failed: {e}")
            raise

        return text_pages

    def extract_tables(self) -> List[List[Dict]]:
        """
        Extract tables from PDF using pdfplumber.

        Returns:
            List of tables per page (each table is a list of row dicts)
        """
        all_tables = []
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                logger.info(f"Extracting tables from {len(pdf.pages)} pages")
                for page_num, page in enumerate(pdf.pages, 1):
                    tables = page.extract_tables()
                    if tables:
                        logger.info(f"Page {page_num}: Found {len(tables)} table(s)")
                        all_tables.append(tables)
                    else:
                        all_tables.append([])
        except Exception as e:
            logger.error(f"Table extraction failed: {e}")

        return all_tables

    def extract_all(self) -> Dict:
        """
        Extract all content from PDF (text, tables, metadata).

        Returns:
            Dictionary containing all extracted data
        """
        logger.info(f"Processing PDF: {self.pdf_path.name}")

        # Try pdfplumber first (better for complex layouts)
        try:
            text_pages = self.extract_text_pdfplumber()
            extraction_method = "pdfplumber"
        except Exception as e:
            logger.warning(f"pdfplumber failed, falling back to PyPDF2: {e}")
            text_pages = self.extract_text_pypdf2()
            extraction_method = "PyPDF2"

        # Extract tables
        tables = self.extract_tables()

        # Check if extraction was successful
        total_chars = sum(len(page) for page in text_pages)
        if total_chars < 50:
            logger.warning(
                f"Low text extraction ({total_chars} chars). "
                "PDF may be scanned/image-based. OCR recommended."
            )

        return {
            'filename': self.pdf_path.name,
            'text_pages': text_pages,
            'tables': tables,
            'metadata': self.metadata,
            'extraction_method': extraction_method,
            'requires_ocr': total_chars < 50,
            'total_pages': len(text_pages),
        }
