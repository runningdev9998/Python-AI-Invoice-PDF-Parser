#!/usr/bin/env python3
"""
AI-Assisted Invoice PDF Parser
Main entry point for parsing PDF invoices and extracting line items and totals.

Usage:
    python main.py <pdf_file_or_directory> [options]

Example:
    python main.py invoice.pdf
    python main.py ./invoices/ --output-dir ./output
    python main.py invoice.pdf --ocr --output-dir ./results
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import List

from invoice_parser import (
    PDFExtractor,
    OCRProcessor,
    LineItemParser,
    JSONExporter,
    ExcelExporter,
)
from invoice_parser.utils import (
    find_pdf_files,
    sanitize_filename,
    calculate_accuracy_score,
    validate_invoice_data,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def process_single_invoice(
    pdf_path: Path,
    output_dir: Path,
    use_ocr: bool = False,
    force_ocr: bool = False,
) -> dict:
    """
    Process a single invoice PDF file.

    Args:
        pdf_path: Path to PDF file
        output_dir: Output directory for results
        use_ocr: Enable OCR for scanned PDFs
        force_ocr: Force OCR even if text extraction works

    Returns:
        Parsed invoice data dictionary
    """
    logger.info(f"Processing: {pdf_path.name}")
    logger.info("=" * 80)

    text_content = ""

    # Step 1: Extract text from PDF
    if force_ocr:
        logger.info("Forcing OCR processing")
        ocr = OCRProcessor(str(pdf_path))
        text_pages = ocr.process_pdf()
        text_content = "\n\n".join(text_pages)
    else:
        try:
            extractor = PDFExtractor(str(pdf_path))
            result = extractor.extract_all()

            # Combine all pages
            text_content = "\n\n".join(result['text_pages'])

            # Check if OCR is needed
            if result['requires_ocr'] and use_ocr:
                logger.warning("Low text extraction detected. Switching to OCR...")
                ocr = OCRProcessor(str(pdf_path))
                text_pages = ocr.process_pdf()
                text_content = "\n\n".join(text_pages)

        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            if use_ocr:
                logger.info("Attempting OCR as fallback...")
                try:
                    ocr = OCRProcessor(str(pdf_path))
                    text_pages = ocr.process_pdf()
                    text_content = "\n\n".join(text_pages)
                except Exception as ocr_error:
                    logger.error(f"OCR also failed: {ocr_error}")
                    raise
            else:
                raise

    # Step 2: Parse line items and total
    parser = LineItemParser(text_content)
    invoice_data = parser.parse_invoice()

    # Add source file info
    invoice_data['source_file'] = pdf_path.name
    invoice_data['source_path'] = str(pdf_path)

    # Calculate accuracy score
    accuracy = calculate_accuracy_score(invoice_data)
    invoice_data['accuracy_score'] = accuracy

    # Validate data
    issues = validate_invoice_data(invoice_data)
    invoice_data['validation_issues'] = issues

    # Log summary
    logger.info("\n--- Parsing Summary ---")
    logger.info(f"Invoice Number: {invoice_data['metadata'].get('invoice_number', 'N/A')}")
    logger.info(f"Invoice Date: {invoice_data['metadata'].get('invoice_date', 'N/A')}")
    logger.info(f"Line Items: {len(invoice_data['line_items'])}")

    if invoice_data['total']:
        logger.info(f"Total Amount: ${invoice_data['total']['amount']:.2f}")
    else:
        logger.warning("Total amount not found!")

    logger.info(f"Accuracy Score: {accuracy:.1%}")

    if issues:
        logger.warning(f"Validation Issues: {len(issues)}")
        for issue in issues:
            logger.warning(f"  - {issue}")

    # Step 3: Export to JSON and Excel
    base_name = sanitize_filename(pdf_path.stem)

    # JSON Export
    json_path = output_dir / f"{base_name}.json"
    JSONExporter.export(invoice_data, str(json_path))

    # Excel Export
    excel_path = output_dir / f"{base_name}.xlsx"
    excel_exporter = ExcelExporter()
    excel_exporter.export(invoice_data, str(excel_path))

    logger.info(f"\nOutputs saved:")
    logger.info(f"  JSON: {json_path}")
    logger.info(f"  Excel: {excel_path}")
    logger.info("=" * 80)

    return invoice_data


def process_batch(
    pdf_files: List[Path],
    output_dir: Path,
    use_ocr: bool = False,
    force_ocr: bool = False,
) -> List[dict]:
    """
    Process multiple invoice PDFs.

    Args:
        pdf_files: List of PDF file paths
        output_dir: Output directory
        use_ocr: Enable OCR for scanned PDFs
        force_ocr: Force OCR for all files

    Returns:
        List of parsed invoice data dictionaries
    """
    results = []

    for idx, pdf_path in enumerate(pdf_files, 1):
        logger.info(f"\n[{idx}/{len(pdf_files)}] Processing: {pdf_path.name}")

        try:
            result = process_single_invoice(pdf_path, output_dir, use_ocr, force_ocr)
            results.append(result)

        except Exception as e:
            logger.error(f"Failed to process {pdf_path.name}: {e}")
            # Continue with next file
            continue

    return results


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='AI-Assisted Invoice PDF Parser - Extract line items and totals from PDF invoices',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process single invoice
  python main.py invoice.pdf

  # Process all invoices in directory
  python main.py ./invoices/

  # Enable OCR for scanned documents
  python main.py invoice.pdf --ocr

  # Force OCR processing
  python main.py invoice.pdf --force-ocr

  # Specify output directory
  python main.py invoice.pdf --output-dir ./results

  # Process directory with custom output
  python main.py ./invoices/ --output-dir ./output --ocr
        """
    )

    parser.add_argument(
        'input',
        type=str,
        help='PDF file or directory containing PDF files'
    )

    parser.add_argument(
        '--output-dir', '-o',
        type=str,
        default='./output',
        help='Output directory for JSON and Excel files (default: ./output)'
    )

    parser.add_argument(
        '--ocr',
        action='store_true',
        help='Enable OCR for scanned/image-based PDFs (requires Tesseract)'
    )

    parser.add_argument(
        '--force-ocr',
        action='store_true',
        help='Force OCR processing even if text extraction works'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose debug logging'
    )

    args = parser.parse_args()

    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Validate input
    input_path = Path(args.input)
    if not input_path.exists():
        logger.error(f"Input path does not exist: {args.input}")
        sys.exit(1)

    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"Output directory: {output_dir.absolute()}")

    # Determine if single file or directory
    if input_path.is_file():
        if input_path.suffix.lower() != '.pdf':
            logger.error("Input file must be a PDF")
            sys.exit(1)

        pdf_files = [input_path]

    elif input_path.is_dir():
        try:
            pdf_files = find_pdf_files(input_path)
            if not pdf_files:
                logger.error(f"No PDF files found in: {input_path}")
                sys.exit(1)
        except Exception as e:
            logger.error(f"Error scanning directory: {e}")
            sys.exit(1)
    else:
        logger.error("Input must be a PDF file or directory")
        sys.exit(1)

    # Process files
    logger.info(f"Found {len(pdf_files)} PDF file(s) to process")

    try:
        results = process_batch(
            pdf_files,
            output_dir,
            use_ocr=args.ocr,
            force_ocr=args.force_ocr
        )

        # Summary
        logger.info("\n" + "=" * 80)
        logger.info("PROCESSING COMPLETE")
        logger.info(f"Total files processed: {len(results)}/{len(pdf_files)}")

        if results:
            avg_accuracy = sum(r['accuracy_score'] for r in results) / len(results)
            logger.info(f"Average accuracy: {avg_accuracy:.1%}")

            total_items = sum(len(r['line_items']) for r in results)
            logger.info(f"Total line items extracted: {total_items}")

        logger.info(f"Results saved to: {output_dir.absolute()}")
        logger.info("=" * 80)

    except KeyboardInterrupt:
        logger.warning("\nProcessing interrupted by user")
        sys.exit(1)

    except Exception as e:
        logger.error(f"Processing failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
