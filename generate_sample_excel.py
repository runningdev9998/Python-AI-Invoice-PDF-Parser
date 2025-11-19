#!/usr/bin/env python3
"""
Generate sample Excel output for demonstration purposes.
This script creates a sample Excel file showing the expected output format.
"""

import json
from pathlib import Path
from invoice_parser.exporters import ExcelExporter

# Load sample JSON data
sample_json_path = Path("sample_outputs/sample_invoice.json")

if not sample_json_path.exists():
    print(f"Error: {sample_json_path} not found")
    exit(1)

with open(sample_json_path, 'r') as f:
    invoice_data = json.load(f)

# Remove notes field (not part of standard export)
if 'notes' in invoice_data:
    del invoice_data['notes']

# Generate Excel file
excel_output_path = Path("sample_outputs/sample_invoice.xlsx")
excel_exporter = ExcelExporter()
excel_exporter.export(invoice_data, str(excel_output_path))

print(f"Sample Excel file created: {excel_output_path}")
print(f"Sample JSON file: {sample_json_path}")
print("\nThese files demonstrate the output format of the invoice parser.")
