#!/usr/bin/env python3
"""
Example usage of the Invoice Parser API.
This script demonstrates how to use the parser programmatically.
"""

from pathlib import Path
from invoice_parser import (
    PDFExtractor,
    OCRProcessor,
    LineItemParser,
    JSONExporter,
    ExcelExporter,
)
from invoice_parser.utils import (
    find_pdf_files,
    calculate_accuracy_score,
    validate_invoice_data,
    format_currency,
)


def example_1_basic_parsing():
    """Example 1: Basic invoice parsing from a single PDF."""
    print("=" * 80)
    print("Example 1: Basic Invoice Parsing")
    print("=" * 80)

    # Path to your invoice PDF
    pdf_path = "path/to/your/invoice.pdf"

    # Check if file exists
    if not Path(pdf_path).exists():
        print(f"Note: {pdf_path} does not exist. This is a demonstration.")
        print("Replace with your actual PDF path to run this example.\n")
        return

    # Step 1: Extract text from PDF
    extractor = PDFExtractor(pdf_path)
    result = extractor.extract_all()

    # Combine all pages into single text
    full_text = "\n\n".join(result['text_pages'])

    # Step 2: Parse invoice data
    parser = LineItemParser(full_text)
    invoice_data = parser.parse_invoice()

    # Step 3: Display results
    print(f"\nInvoice Number: {invoice_data['metadata'].get('invoice_number', 'N/A')}")
    print(f"Invoice Date: {invoice_data['metadata'].get('invoice_date', 'N/A')}")
    print(f"\nLine Items: {len(invoice_data['line_items'])}")

    for idx, item in enumerate(invoice_data['line_items'], 1):
        print(f"  {idx}. {item['description']}")
        print(f"     Qty: {item['quantity']}, "
              f"Price: {format_currency(item['unit_price'])}, "
              f"Total: {format_currency(item['line_total'])}")

    if invoice_data['total']:
        print(f"\nTotal: {format_currency(invoice_data['total']['amount'])}")

    # Step 4: Export to JSON and Excel
    JSONExporter.export(invoice_data, "output.json")
    excel_exporter = ExcelExporter()
    excel_exporter.export(invoice_data, "output.xlsx")

    print("\nExported to: output.json and output.xlsx")


def example_2_with_ocr():
    """Example 2: Parsing scanned invoice with OCR."""
    print("=" * 80)
    print("Example 2: Parsing Scanned Invoice with OCR")
    print("=" * 80)

    pdf_path = "path/to/scanned/invoice.pdf"

    if not Path(pdf_path).exists():
        print(f"Note: {pdf_path} does not exist. This is a demonstration.")
        print("Replace with your actual scanned PDF path to run this example.\n")
        return

    # Process with OCR
    ocr_processor = OCRProcessor(pdf_path, dpi=300)
    text_pages = ocr_processor.process_pdf()

    # Combine all pages
    full_text = "\n\n".join(text_pages)

    # Parse the extracted text
    parser = LineItemParser(full_text)
    invoice_data = parser.parse_invoice()

    print(f"\nExtracted {len(invoice_data['line_items'])} line items")
    print(f"Total: {format_currency(invoice_data['total']['amount']) if invoice_data['total'] else 'N/A'}")

    # Export results
    JSONExporter.export(invoice_data, "ocr_output.json")


def example_3_batch_processing():
    """Example 3: Batch processing multiple invoices."""
    print("=" * 80)
    print("Example 3: Batch Processing Multiple Invoices")
    print("=" * 80)

    invoices_dir = "path/to/invoices/directory"

    if not Path(invoices_dir).exists():
        print(f"Note: {invoices_dir} does not exist. This is a demonstration.")
        print("Replace with your actual directory path to run this example.\n")
        return

    # Find all PDFs in directory
    pdf_files = find_pdf_files(invoices_dir)
    print(f"Found {len(pdf_files)} PDF files")

    # Process each invoice
    all_invoices = []

    for idx, pdf_path in enumerate(pdf_files, 1):
        print(f"\nProcessing {idx}/{len(pdf_files)}: {pdf_path.name}")

        try:
            # Extract and parse
            extractor = PDFExtractor(str(pdf_path))
            result = extractor.extract_all()
            text = "\n\n".join(result['text_pages'])

            parser = LineItemParser(text)
            invoice_data = parser.parse_invoice()

            # Add to collection
            all_invoices.append(invoice_data)

            # Show summary
            accuracy = calculate_accuracy_score(invoice_data)
            print(f"  Items: {len(invoice_data['line_items'])}, "
                  f"Accuracy: {accuracy:.1%}")

        except Exception as e:
            print(f"  Error: {e}")
            continue

    # Export all invoices to single files
    if all_invoices:
        JSONExporter.export_batch(all_invoices, "all_invoices.json")
        excel_exporter = ExcelExporter()
        excel_exporter.export_batch(all_invoices, "all_invoices.xlsx")

        print(f"\nProcessed {len(all_invoices)} invoices successfully")
        print("Exported to: all_invoices.json and all_invoices.xlsx")


def example_4_validation():
    """Example 4: Data validation and quality checks."""
    print("=" * 80)
    print("Example 4: Data Validation and Quality Checks")
    print("=" * 80)

    pdf_path = "path/to/invoice.pdf"

    if not Path(pdf_path).exists():
        print(f"Note: {pdf_path} does not exist. This is a demonstration.")
        print("Replace with your actual PDF path to run this example.\n")
        return

    # Extract and parse
    extractor = PDFExtractor(pdf_path)
    result = extractor.extract_all()
    text = "\n\n".join(result['text_pages'])

    parser = LineItemParser(text)
    invoice_data = parser.parse_invoice()

    # Calculate accuracy score
    accuracy = calculate_accuracy_score(invoice_data)
    print(f"\nAccuracy Score: {accuracy:.1%}")

    # Validate data
    issues = validate_invoice_data(invoice_data)

    if issues:
        print("\nValidation Issues Found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("\nNo validation issues found!")

    # Check total consistency
    if invoice_data.get('total_match') is False:
        print(f"\nWarning: Total mismatch detected")
        print(f"  Calculated: {format_currency(invoice_data['calculated_subtotal'])}")
        print(f"  Extracted: {format_currency(invoice_data['total']['amount'])}")
        print(f"  Difference: {format_currency(invoice_data['total_difference'])}")
        print("  (This might be due to tax, shipping, or discounts)")


def example_5_custom_parsing():
    """Example 5: Custom field extraction."""
    print("=" * 80)
    print("Example 5: Custom Field Extraction")
    print("=" * 80)

    # This example shows how to extend the parser for custom fields
    sample_text = """
    INVOICE #12345
    Date: 2024-01-15
    PO Number: PO-2024-789
    Due Date: 2024-02-15

    Item                  Qty    Price     Total
    Widget A              5      $10.00    $50.00
    Widget B              3      $15.00    $45.00

    Subtotal: $95.00
    Tax (8%): $7.60
    Total: $102.60
    """

    # Parse with standard parser
    parser = LineItemParser(sample_text)
    invoice_data = parser.parse_invoice()

    print("\nStandard Extraction:")
    print(f"  Invoice Number: {invoice_data['metadata'].get('invoice_number', 'N/A')}")
    print(f"  Date: {invoice_data['metadata'].get('invoice_date', 'N/A')}")
    print(f"  Line Items: {len(invoice_data['line_items'])}")
    print(f"  Total: {format_currency(invoice_data['total']['amount']) if invoice_data['total'] else 'N/A'}")

    # Note: To extract custom fields like PO Number or Due Date,
    # you would extend the LineItemParser class as shown in the README


def main():
    """Run all examples."""
    print("\n" + "=" * 80)
    print("INVOICE PARSER - EXAMPLE USAGE")
    print("=" * 80 + "\n")

    examples = [
        example_1_basic_parsing,
        example_2_with_ocr,
        example_3_batch_processing,
        example_4_validation,
        example_5_custom_parsing,
    ]

    for example_func in examples:
        try:
            example_func()
            print()
        except Exception as e:
            print(f"Error in {example_func.__name__}: {e}\n")

    print("=" * 80)
    print("Examples complete!")
    print("=" * 80)


if __name__ == '__main__':
    main()
