# Quick Start Guide

Get up and running with the Invoice PDF Parser in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Installation (3 steps)

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/Python-AI-Invoice-PDF-Parser.git
cd Python-AI-Invoice-PDF-Parser
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. (Optional) Install Tesseract OCR
Only needed for scanned/image-based PDFs.

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr poppler-utils
```

**macOS:**
```bash
brew install tesseract poppler
```

## Basic Usage

### Parse a single invoice

Place your invoice PDF in the project directory, then run:

```bash
python main.py your_invoice.pdf
```

This creates two files in `./output/`:
- `your_invoice.json` - Structured data
- `your_invoice.xlsx` - Excel spreadsheet

### Parse multiple invoices

Put all your invoices in a directory:

```bash
python main.py ./invoices/
```

### With scanned PDFs

If your PDF is scanned (image-based), add the `--ocr` flag:

```bash
python main.py scanned_invoice.pdf --ocr
```

## What Gets Extracted?

The parser automatically finds:
- **Line Items**: Product/service descriptions, quantities, prices
- **Total Amount**: Invoice total
- **Metadata**: Invoice number, date, vendor info (when available)

## Output Examples

### JSON Output
```json
{
  "metadata": {
    "invoice_number": "INV-12345",
    "invoice_date": "2024-01-15"
  },
  "line_items": [
    {
      "description": "Product A",
      "quantity": 2,
      "unit_price": 50.00,
      "line_total": 100.00
    }
  ],
  "total": {
    "amount": 108.50
  }
}
```

### Excel Output
Professional spreadsheet with:
- Invoice metadata header
- Formatted line items table
- Calculated totals section

## Common Options

```bash
# Specify output directory
python main.py invoice.pdf --output-dir ./results

# Enable verbose logging
python main.py invoice.pdf --verbose

# Force OCR (even for digital PDFs)
python main.py invoice.pdf --force-ocr

# Get help
python main.py --help
```

## Programmatic Usage

Use the parser in your Python code:

```python
from invoice_parser import PDFExtractor, LineItemParser, JSONExporter

# Extract text
extractor = PDFExtractor("invoice.pdf")
text = "\n".join(extractor.extract_all()['text_pages'])

# Parse invoice
parser = LineItemParser(text)
data = parser.parse_invoice()

# Export
JSONExporter.export(data, "output.json")
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [example_usage.py](example_usage.py) for code examples
- See [CONTRIBUTING.md](CONTRIBUTING.md) to extend the parser
- View sample outputs in [sample_outputs/](sample_outputs/)

## Troubleshooting

**No text extracted?**
→ Try with `--ocr` flag

**OCR not working?**
→ Install Tesseract (see Installation step 3)

**Poor accuracy?**
→ Check the PDF quality or customize parsing rules

**Need help?**
→ Open an issue on GitHub

## Support

- Documentation: [README.md](README.md)
- Examples: [example_usage.py](example_usage.py)
- Issues: GitHub Issues

Happy parsing! 📄✨
