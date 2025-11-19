"""
Export Module
Export parsed invoice data to JSON and Excel formats.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JSONExporter:
    """Export invoice data to JSON format."""

    @staticmethod
    def export(data: Dict, output_path: str, pretty: bool = True) -> None:
        """
        Export invoice data to JSON file.

        Args:
            data: Invoice data dictionary
            output_path: Path to output JSON file
            pretty: If True, use pretty printing with indentation
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                if pretty:
                    json.dump(data, f, indent=2, ensure_ascii=False, default=str)
                else:
                    json.dump(data, f, ensure_ascii=False, default=str)

            logger.info(f"JSON exported successfully to: {output_file}")

        except Exception as e:
            logger.error(f"JSON export failed: {e}")
            raise

    @staticmethod
    def export_batch(invoices: List[Dict], output_path: str) -> None:
        """
        Export multiple invoices to a single JSON file.

        Args:
            invoices: List of invoice data dictionaries
            output_path: Path to output JSON file
        """
        batch_data = {
            'export_timestamp': datetime.now().isoformat(),
            'invoice_count': len(invoices),
            'invoices': invoices,
        }

        JSONExporter.export(batch_data, output_path)


class ExcelExporter:
    """Export invoice data to Excel (.xlsx) format."""

    # Style definitions
    HEADER_FILL = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    HEADER_FONT = Font(color='FFFFFF', bold=True, size=12)
    TOTAL_FILL = PatternFill(start_color='D9E1F2', end_color='D9E1F2', fill_type='solid')
    TOTAL_FONT = Font(bold=True, size=11)
    BORDER = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    def __init__(self):
        """Initialize Excel exporter."""
        self.workbook = None
        self.worksheet = None

    def create_workbook(self) -> None:
        """Create new Excel workbook."""
        self.workbook = openpyxl.Workbook()
        self.worksheet = self.workbook.active
        self.worksheet.title = "Invoice Data"

    def write_metadata(self, metadata: Dict, start_row: int = 1) -> int:
        """
        Write invoice metadata to worksheet.

        Args:
            metadata: Metadata dictionary
            start_row: Starting row number

        Returns:
            Next available row number
        """
        ws = self.worksheet
        current_row = start_row

        # Title
        ws.merge_cells(f'A{current_row}:D{current_row}')
        cell = ws[f'A{current_row}']
        cell.value = 'INVOICE DETAILS'
        cell.font = Font(bold=True, size=14)
        cell.alignment = Alignment(horizontal='center')
        current_row += 1

        # Metadata fields
        metadata_fields = [
            ('Invoice Number:', metadata.get('invoice_number', 'N/A')),
            ('Invoice Date:', metadata.get('invoice_date', 'N/A')),
            ('Vendor:', metadata.get('vendor_name', 'N/A')),
            ('Customer:', metadata.get('customer_name', 'N/A')),
        ]

        for label, value in metadata_fields:
            ws[f'A{current_row}'] = label
            ws[f'A{current_row}'].font = Font(bold=True)
            ws[f'B{current_row}'] = value
            current_row += 1

        current_row += 1  # Add spacing
        return current_row

    def write_line_items(self, line_items: List[Dict], start_row: int) -> int:
        """
        Write line items table to worksheet.

        Args:
            line_items: List of line item dictionaries
            start_row: Starting row number

        Returns:
            Next available row number
        """
        ws = self.worksheet
        current_row = start_row

        # Table headers
        headers = ['#', 'Description', 'Quantity', 'Unit Price', 'Line Total']
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=current_row, column=col_num)
            cell.value = header
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.BORDER

        current_row += 1

        # Line items
        for idx, item in enumerate(line_items, 1):
            ws.cell(row=current_row, column=1, value=idx)
            ws.cell(row=current_row, column=2, value=item.get('description', ''))
            ws.cell(row=current_row, column=3, value=item.get('quantity', 1))
            ws.cell(row=current_row, column=4, value=item.get('unit_price', 0))
            ws.cell(row=current_row, column=5, value=item.get('line_total', 0))

            # Format currency columns
            ws.cell(row=current_row, column=4).number_format = '$#,##0.00'
            ws.cell(row=current_row, column=5).number_format = '$#,##0.00'

            # Apply borders
            for col in range(1, 6):
                ws.cell(row=current_row, column=col).border = self.BORDER

            current_row += 1

        return current_row

    def write_totals(self, total_info: Dict, calculated_subtotal: float, start_row: int) -> int:
        """
        Write totals section to worksheet.

        Args:
            total_info: Total information dictionary
            calculated_subtotal: Calculated subtotal from line items
            start_row: Starting row number

        Returns:
            Next available row number
        """
        ws = self.worksheet
        current_row = start_row + 1

        # Subtotal
        ws.cell(row=current_row, column=4, value='Subtotal:')
        ws.cell(row=current_row, column=4).font = self.TOTAL_FONT
        ws.cell(row=current_row, column=4).alignment = Alignment(horizontal='right')

        ws.cell(row=current_row, column=5, value=calculated_subtotal)
        ws.cell(row=current_row, column=5).number_format = '$#,##0.00'
        ws.cell(row=current_row, column=5).font = Font(bold=True)
        current_row += 1

        # Grand Total
        if total_info:
            ws.cell(row=current_row, column=4, value='TOTAL:')
            ws.cell(row=current_row, column=4).font = Font(bold=True, size=12)
            ws.cell(row=current_row, column=4).alignment = Alignment(horizontal='right')
            ws.cell(row=current_row, column=4).fill = self.TOTAL_FILL

            ws.cell(row=current_row, column=5, value=total_info['amount'])
            ws.cell(row=current_row, column=5).number_format = '$#,##0.00'
            ws.cell(row=current_row, column=5).font = Font(bold=True, size=12)
            ws.cell(row=current_row, column=5).fill = self.TOTAL_FILL

        return current_row

    def adjust_column_widths(self) -> None:
        """Auto-adjust column widths for better readability."""
        ws = self.worksheet

        column_widths = {
            'A': 8,   # Number
            'B': 50,  # Description
            'C': 12,  # Quantity
            'D': 15,  # Unit Price
            'E': 15,  # Line Total
        }

        for col_letter, width in column_widths.items():
            ws.column_dimensions[col_letter].width = width

    def export(self, data: Dict, output_path: str) -> None:
        """
        Export invoice data to Excel file.

        Args:
            data: Invoice data dictionary
            output_path: Path to output Excel file
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            # Create workbook
            self.create_workbook()

            # Write metadata
            current_row = self.write_metadata(data.get('metadata', {}))

            # Write line items
            line_items = data.get('line_items', [])
            if line_items:
                current_row = self.write_line_items(line_items, current_row)

                # Write totals
                calculated_subtotal = data.get('calculated_subtotal', 0)
                total_info = data.get('total', {})
                self.write_totals(total_info, calculated_subtotal, current_row)

            # Adjust formatting
            self.adjust_column_widths()

            # Save workbook
            self.workbook.save(output_file)
            logger.info(f"Excel exported successfully to: {output_file}")

        except Exception as e:
            logger.error(f"Excel export failed: {e}")
            raise

    def export_batch(self, invoices: List[Dict], output_path: str) -> None:
        """
        Export multiple invoices to Excel with separate sheets.

        Args:
            invoices: List of invoice data dictionaries
            output_path: Path to output Excel file
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            self.workbook = openpyxl.Workbook()
            # Remove default sheet
            self.workbook.remove(self.workbook.active)

            for idx, invoice in enumerate(invoices, 1):
                # Create new sheet for each invoice
                sheet_name = f"Invoice_{idx}"
                if invoice.get('metadata', {}).get('invoice_number'):
                    sheet_name = invoice['metadata']['invoice_number'][:31]  # Excel limit

                self.worksheet = self.workbook.create_sheet(title=sheet_name)

                # Write invoice data
                current_row = self.write_metadata(invoice.get('metadata', {}))
                line_items = invoice.get('line_items', [])

                if line_items:
                    current_row = self.write_line_items(line_items, current_row)
                    calculated_subtotal = invoice.get('calculated_subtotal', 0)
                    total_info = invoice.get('total', {})
                    self.write_totals(total_info, calculated_subtotal, current_row)

                self.adjust_column_widths()

            # Save workbook
            self.workbook.save(output_file)
            logger.info(f"Batch Excel exported successfully to: {output_file}")

        except Exception as e:
            logger.error(f"Batch Excel export failed: {e}")
            raise
