# AI-Assisted Invoice PDF Parser

A robust, intelligent Python tool for extracting line items and totals from vendor PDF invoices. Handles various invoice layouts with smart pattern recognition and supports both digital and scanned documents via OCR.

## Features

- **Multi-Strategy Extraction**: Uses pdfplumber, PyPDF2, and Tesseract OCR for maximum compatibility
- **Intelligent Parsing**: Recognizes different invoice layouts and table structures
- **Line Item Detection**: Automatically extracts descriptions, quantities, prices, and totals
- **Dual Output**: Exports to both JSON and Excel (.xlsx) formats
- **Batch Processing**: Process single files or entire directories
- **Validation**: Built-in accuracy scoring and data validation
- **Modular Design**: Clean, extensible codebase with clear separation of concerns

## Requirements

- Python 3.8 or higher
- Tesseract OCR (optional, for scanned PDFs)

### Installing Tesseract OCR

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
sudo apt-get install poppler-utils  # For pdf2image
```

**macOS:**
```bash
brew install tesseract
brew install poppler
```

**Windows:**
Download installer from: https://github.com/UB-Mannheim/tesseract/wiki

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/Python-AI-Invoice-PDF-Parser.git
cd Python-AI-Invoice-PDF-Parser
```

2. Create and activate a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

**Process a single invoice:**
```bash
python main.py invoice.pdf
```

This will create two files in the `./output/` directory:
- `invoice.json` - Structured JSON data
- `invoice.xlsx` - Formatted Excel workbook

## Usage

### Basic Commands

```bash
# Process single PDF
python main.py invoice.pdf

# Process all PDFs in a directory
python main.py ./invoices/

# Specify custom output directory
python main.py invoice.pdf --output-dir ./results

# Enable OCR for scanned documents
python main.py scanned_invoice.pdf --ocr

# Force OCR processing (even for digital PDFs)
python main.py invoice.pdf --force-ocr

# Verbose logging for debugging
python main.py invoice.pdf --verbose
```

### Command-Line Options

| Option | Description |
|--------|-------------|
| `input` | PDF file or directory containing PDFs (required) |
| `--output-dir, -o` | Output directory (default: `./output`) |
| `--ocr` | Enable OCR for scanned/image-based PDFs |
| `--force-ocr` | Force OCR even if text extraction works |
| `--verbose, -v` | Enable debug logging |

### Python API Usage

```python
from invoice_parser import PDFExtractor, LineItemParser, JSONExporter, ExcelExporter

# Extract text from PDF
extractor = PDFExtractor("invoice.pdf")
result = extractor.extract_all()
text = "\n\n".join(result['text_pages'])

# Parse line items and total
parser = LineItemParser(text)
invoice_data = parser.parse_invoice()

# Export results
JSONExporter.export(invoice_data, "output.json")
excel_exporter = ExcelExporter()
excel_exporter.export(invoice_data, "output.xlsx")
```

## Output Format

### JSON Structure

```json
{
  "metadata": {
    "invoice_number": "INV-12345",
    "invoice_date": "2024-01-15",
    "vendor_name": "Example Corp",
    "customer_name": "John Doe"
  },
  "line_items": [
    {
      "description": "Product A",
      "quantity": 2,
      "unit_price": 50.00,
      "line_total": 100.00,
      "original_line": "Product A    2    $50.00    $100.00"
    }
  ],
  "total": {
    "amount": 108.50,
    "original_string": "$108.50",
    "confidence": 0.9
  },
  "calculated_subtotal": 100.00,
  "accuracy_score": 0.85,
  "validation_issues": []
}
```

### Excel Output

The Excel file contains:
- **Invoice Details**: Metadata section with invoice number, date, vendor, etc.
- **Line Items Table**: Formatted table with columns for description, quantity, unit price, and total
- **Totals Section**: Subtotal and grand total with professional formatting

## Project Structure

```
Python-AI-Invoice-PDF-Parser/
├── invoice_parser/
│   ├── __init__.py           # Package initialization
│   ├── pdf_extractor.py      # PDF text extraction (pdfplumber, PyPDF2)
│   ├── ocr_processor.py      # OCR processing (Tesseract)
│   ├── line_item_parser.py   # Intelligent line item extraction
│   ├── exporters.py          # JSON and Excel exporters
│   └── utils.py              # Helper functions
├── main.py                   # Command-line entry point
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── sample_outputs/           # Example outputs
└── test_invoices/            # Test invoice PDFs (add your own)
```

## Extending the Parser

### Adding Custom Field Extraction Rules

Edit `invoice_parser/line_item_parser.py` and modify the `LineItemParser` class:

```python
# Add custom keywords for totals
TOTAL_KEYWORDS = [
    r'total[\s:]*',
    r'your_custom_keyword[\s:]*',  # Add here
]

# Add custom metadata extraction
def extract_custom_field(self) -> str:
    """Extract custom field from invoice."""
    pattern = r'custom_pattern'
    for line in self.lines:
        match = re.search(pattern, line, re.IGNORECASE)
        if match:
            return match.group(1)
    return None
```

### Adding New Export Formats

Create a new exporter class in `invoice_parser/exporters.py`:

```python
class CSVExporter:
    """Export invoice data to CSV format."""

    @staticmethod
    def export(data: Dict, output_path: str) -> None:
        """Export to CSV."""
        import csv
        # Your implementation here
```

### Customizing Table Detection

Modify `_extract_from_table_pattern()` in `line_item_parser.py`:

```python
def _extract_from_table_pattern(self) -> List[Dict]:
    # Adjust header patterns for your invoice format
    header_patterns = [
        r'(item|sku)',      # Item identifier
        r'(desc|name)',     # Description
        # Add your patterns
    ]
    # Adjust parsing logic as needed
```

## Troubleshooting

### No text extracted from PDF

**Solution**: The PDF may be scanned/image-based. Use the `--ocr` flag:
```bash
python main.py invoice.pdf --ocr
```

### OCR not working

**Error**: `TesseractNotFoundError`

**Solution**: Install Tesseract OCR (see Requirements section above)

### Poor extraction accuracy

**Solutions**:
1. Try forcing OCR for better quality: `python main.py invoice.pdf --force-ocr`
2. Check if the invoice has an unusual layout
3. Use verbose mode to debug: `python main.py invoice.pdf --verbose`
4. Customize extraction patterns in `line_item_parser.py`

### Missing line items

**Cause**: Invoice format not recognized by default patterns

**Solution**: Extend the parser with custom rules (see "Extending the Parser" section)

## Performance Considerations

- **Digital PDFs**: ~1-2 seconds per page
- **OCR Processing**: ~5-10 seconds per page (depends on DPI and complexity)
- **Batch Processing**: Files are processed sequentially; errors don't stop the batch

## Advanced Features

### Image Enhancement for OCR

The `OCRProcessor` includes image enhancement for better accuracy:

```python
from invoice_parser import OCRProcessor

ocr = OCRProcessor("scanned_invoice.pdf")
text_pages = ocr.process_with_enhancement()  # Uses image enhancement
```

### Confidence Scoring

Each extraction includes confidence scores:

```python
invoice_data = parser.parse_invoice()
print(f"Accuracy: {invoice_data['accuracy_score']:.1%}")

# Check validation issues
if invoice_data['validation_issues']:
    for issue in invoice_data['validation_issues']:
        print(f"Warning: {issue}")
```

### Batch Export

Process multiple invoices and export to a single file:

```python
from invoice_parser.exporters import JSONExporter, ExcelExporter

invoices = []  # List of parsed invoice data
JSONExporter.export_batch(invoices, "all_invoices.json")

excel_exporter = ExcelExporter()
excel_exporter.export_batch(invoices, "all_invoices.xlsx")
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Commit with clear messages: `git commit -m "Add feature"`
5. Push and create a pull request

## License

See the [LICENSE](LICENSE) file for details.

## Support

For issues, questions, or feature requests, please open an issue on GitHub.

## Changelog

### Version 1.0.0
- Initial release
- Support for pdfplumber and PyPDF2 extraction
- Tesseract OCR integration
- Intelligent line item parsing
- JSON and Excel export
- Batch processing capabilities
- Validation and accuracy scoring

## Acknowledgments

- Built with [pdfplumber](https://github.com/jsvine/pdfplumber)
- OCR powered by [Tesseract](https://github.com/tesseract-ocr/tesseract)
- Excel export using [openpyxl](https://openpyxl.readthedocs.io/)
