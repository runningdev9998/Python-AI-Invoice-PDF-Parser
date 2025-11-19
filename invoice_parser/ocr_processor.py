"""
OCR Processing Module
Handles optical character recognition for scanned/image-based PDFs.
"""

import logging
from pathlib import Path
from typing import List, Optional
from PIL import Image
import pytesseract
import pdf2image
import io

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OCRProcessor:
    """Process scanned PDFs using Tesseract OCR."""

    def __init__(self, pdf_path: str, dpi: int = 300, lang: str = 'eng'):
        """
        Initialize OCR processor.

        Args:
            pdf_path: Path to the PDF file
            dpi: Resolution for image conversion (higher = better quality, slower)
            lang: Tesseract language code (default: English)
        """
        self.pdf_path = Path(pdf_path)
        self.dpi = dpi
        self.lang = lang

        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    def convert_pdf_to_images(self) -> List[Image.Image]:
        """
        Convert PDF pages to images.

        Returns:
            List of PIL Image objects
        """
        try:
            logger.info(f"Converting PDF to images at {self.dpi} DPI")
            images = pdf2image.convert_from_path(
                self.pdf_path,
                dpi=self.dpi,
                fmt='png'
            )
            logger.info(f"Converted {len(images)} pages to images")
            return images
        except Exception as e:
            logger.error(f"PDF to image conversion failed: {e}")
            raise

    def extract_text_from_image(self, image: Image.Image) -> str:
        """
        Extract text from a single image using Tesseract.

        Args:
            image: PIL Image object

        Returns:
            Extracted text
        """
        try:
            # Configure Tesseract for better invoice parsing
            custom_config = r'--oem 3 --psm 6'  # PSM 6: Uniform block of text
            text = pytesseract.image_to_string(
                image,
                lang=self.lang,
                config=custom_config
            )
            return text
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return ""

    def extract_text_with_confidence(self, image: Image.Image) -> dict:
        """
        Extract text with confidence scores using Tesseract.

        Args:
            image: PIL Image object

        Returns:
            Dictionary with text and confidence data
        """
        try:
            # Get detailed data including confidence scores
            data = pytesseract.image_to_data(
                image,
                lang=self.lang,
                output_type=pytesseract.Output.DICT
            )

            # Filter out low-confidence results
            text_blocks = []
            for i, conf in enumerate(data['conf']):
                if int(conf) > 30:  # Confidence threshold
                    text = data['text'][i].strip()
                    if text:
                        text_blocks.append({
                            'text': text,
                            'confidence': int(conf),
                            'left': data['left'][i],
                            'top': data['top'][i],
                            'width': data['width'][i],
                            'height': data['height'][i],
                        })

            return {
                'full_text': ' '.join([block['text'] for block in text_blocks]),
                'blocks': text_blocks,
                'avg_confidence': sum(b['confidence'] for b in text_blocks) / len(text_blocks) if text_blocks else 0
            }
        except Exception as e:
            logger.error(f"OCR with confidence failed: {e}")
            return {'full_text': '', 'blocks': [], 'avg_confidence': 0}

    def process_pdf(self, detailed: bool = False) -> List[str]:
        """
        Process entire PDF with OCR.

        Args:
            detailed: If True, include confidence scores and block positions

        Returns:
            List of extracted text per page
        """
        logger.info(f"Starting OCR processing for: {self.pdf_path.name}")

        # Convert PDF to images
        images = self.convert_pdf_to_images()

        # Extract text from each page
        text_pages = []
        for page_num, image in enumerate(images, 1):
            logger.info(f"Processing page {page_num}/{len(images)} with OCR")

            if detailed:
                result = self.extract_text_with_confidence(image)
                logger.info(
                    f"Page {page_num}: Avg confidence {result['avg_confidence']:.1f}%, "
                    f"extracted {len(result['blocks'])} text blocks"
                )
                text_pages.append(result['full_text'])
            else:
                text = self.extract_text_from_image(image)
                logger.info(f"Page {page_num}: Extracted {len(text)} characters")
                text_pages.append(text)

        return text_pages

    def enhance_image(self, image: Image.Image) -> Image.Image:
        """
        Enhance image for better OCR results.

        Args:
            image: Input PIL Image

        Returns:
            Enhanced PIL Image
        """
        from PIL import ImageEnhance, ImageFilter

        # Convert to grayscale
        image = image.convert('L')

        # Increase contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(2.0)

        # Increase sharpness
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(2.0)

        # Apply denoising
        image = image.filter(ImageFilter.MedianFilter(3))

        return image

    def process_with_enhancement(self) -> List[str]:
        """
        Process PDF with image enhancement for better OCR accuracy.

        Returns:
            List of extracted text per page
        """
        logger.info(f"Starting OCR with image enhancement: {self.pdf_path.name}")

        images = self.convert_pdf_to_images()
        text_pages = []

        for page_num, image in enumerate(images, 1):
            logger.info(f"Enhancing and processing page {page_num}/{len(images)}")

            # Enhance image
            enhanced_image = self.enhance_image(image)

            # Extract text
            text = self.extract_text_from_image(enhanced_image)
            logger.info(f"Page {page_num}: Extracted {len(text)} characters")
            text_pages.append(text)

        return text_pages
