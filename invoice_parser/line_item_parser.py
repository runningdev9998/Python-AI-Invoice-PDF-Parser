"""
Line Item Parser Module
Intelligent extraction of line items and totals from invoice text.
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from decimal import Decimal, InvalidOperation
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LineItemParser:
    """Parse line items and totals from invoice text using intelligent pattern matching."""

    # Common currency symbols and patterns
    CURRENCY_SYMBOLS = r'[\$£€¥₹]'
    AMOUNT_PATTERN = r'[\$£€¥₹]?\s*[\d,]+\.?\d{0,2}'

    # Common keywords for totals
    TOTAL_KEYWORDS = [
        r'total[\s:]*',
        r'grand\s+total[\s:]*',
        r'amount\s+due[\s:]*',
        r'balance\s+due[\s:]*',
        r'invoice\s+total[\s:]*',
        r'sum[\s:]*',
        r'net\s+total[\s:]*',
        r'final\s+total[\s:]*',
    ]

    # Keywords for subtotal, tax, etc.
    SUBTOTAL_KEYWORDS = [r'subtotal[\s:]*', r'sub-total[\s:]*', r'sub\s+total[\s:]*']
    TAX_KEYWORDS = [r'tax[\s:]*', r'vat[\s:]*', r'gst[\s:]*', r'sales\s+tax[\s:]*']
    SHIPPING_KEYWORDS = [r'shipping[\s:]*', r'freight[\s:]*', r'delivery[\s:]*']
    DISCOUNT_KEYWORDS = [r'discount[\s:]*', r'deduction[\s:]*']

    def __init__(self, text: str, min_confidence: float = 0.6):
        """
        Initialize line item parser.

        Args:
            text: Invoice text to parse
            min_confidence: Minimum confidence score for extraction (0-1)
        """
        self.text = text
        self.min_confidence = min_confidence
        self.lines = [line.strip() for line in text.split('\n') if line.strip()]

    def extract_amounts(self, text: str) -> List[Tuple[str, Decimal]]:
        """
        Extract all monetary amounts from text.

        Args:
            text: Text to search

        Returns:
            List of (original_string, decimal_value) tuples
        """
        amounts = []
        pattern = self.AMOUNT_PATTERN

        for match in re.finditer(pattern, text, re.IGNORECASE):
            amount_str = match.group().strip()
            try:
                # Clean and convert to Decimal
                cleaned = re.sub(r'[^\d.]', '', amount_str)
                if cleaned:
                    decimal_val = Decimal(cleaned)
                    amounts.append((amount_str, decimal_val))
            except (InvalidOperation, ValueError):
                continue

        return amounts

    def extract_total(self) -> Optional[Dict[str, any]]:
        """
        Extract the invoice total amount.

        Returns:
            Dictionary with total information or None
        """
        logger.info("Extracting invoice total")

        candidates = []

        for line in self.lines:
            line_lower = line.lower()

            # Check if line contains total keyword
            for keyword_pattern in self.TOTAL_KEYWORDS:
                if re.search(keyword_pattern, line_lower):
                    # Extract amounts from this line
                    amounts = self.extract_amounts(line)
                    if amounts:
                        # Usually the largest amount on the total line is the total
                        total_amount = max(amounts, key=lambda x: x[1])
                        candidates.append({
                            'amount': float(total_amount[1]),
                            'original_string': total_amount[0],
                            'line': line,
                            'keyword': keyword_pattern,
                            'confidence': 0.9,  # High confidence for keyword match
                        })

        if candidates:
            # Return the candidate with highest amount (usually the grand total)
            best_candidate = max(candidates, key=lambda x: x['amount'])
            logger.info(f"Found total: {best_candidate['amount']}")
            return best_candidate

        # Fallback: Look for largest amount in document
        logger.warning("No total keyword found, using fallback method")
        all_amounts = []
        for line in self.lines:
            amounts = self.extract_amounts(line)
            all_amounts.extend(amounts)

        if all_amounts:
            largest = max(all_amounts, key=lambda x: x[1])
            return {
                'amount': float(largest[1]),
                'original_string': largest[0],
                'line': '',
                'keyword': 'fallback',
                'confidence': 0.5,  # Lower confidence for fallback
            }

        return None

    def extract_line_items(self) -> List[Dict[str, any]]:
        """
        Extract line items from invoice.

        Returns:
            List of line item dictionaries
        """
        logger.info("Extracting line items")
        line_items = []

        # Strategy 1: Look for tabular patterns (quantity, description, price)
        items_from_table = self._extract_from_table_pattern()
        if items_from_table:
            line_items.extend(items_from_table)

        # Strategy 2: Look for lines with amounts and descriptions
        if not line_items:
            items_from_amounts = self._extract_from_amount_pattern()
            line_items.extend(items_from_amounts)

        logger.info(f"Extracted {len(line_items)} line items")
        return line_items

    def _extract_from_table_pattern(self) -> List[Dict[str, any]]:
        """
        Extract line items assuming tabular layout.

        Returns:
            List of line item dictionaries
        """
        items = []

        # Common table header patterns
        header_patterns = [
            r'(description|item|product|service)',
            r'(qty|quantity|q\.ty)',
            r'(price|rate|unit\s+price)',
            r'(amount|total|line\s+total)',
        ]

        # Find potential header line
        header_idx = None
        for idx, line in enumerate(self.lines):
            line_lower = line.lower()
            matches = sum(1 for pattern in header_patterns if re.search(pattern, line_lower))
            if matches >= 2:  # At least 2 column headers found
                header_idx = idx
                logger.debug(f"Found table header at line {idx}: {line}")
                break

        if header_idx is None:
            return items

        # Parse subsequent lines as potential line items
        for idx in range(header_idx + 1, len(self.lines)):
            line = self.lines[idx]

            # Stop at total/subtotal lines
            if re.search(r'(sub)?total|tax|shipping|discount', line.lower()):
                break

            # Extract amounts from line
            amounts = self.extract_amounts(line)
            if not amounts:
                continue

            # Try to parse quantity (usually a small integer)
            qty_match = re.search(r'\b(\d{1,4})\b', line)
            quantity = int(qty_match.group(1)) if qty_match else 1

            # Extract description (text before first amount)
            first_amount_pos = line.find(amounts[0][0])
            description = line[:first_amount_pos].strip()

            # Clean up description (remove item numbers, bullets)
            description = re.sub(r'^[\d\.\-\*]+\s*', '', description)

            # Determine unit price and total
            if len(amounts) >= 2:
                unit_price = float(amounts[0][1])
                line_total = float(amounts[1][1])
            elif len(amounts) == 1:
                line_total = float(amounts[0][1])
                unit_price = line_total / quantity if quantity > 0 else line_total
            else:
                continue

            if description:  # Only add if we have a description
                items.append({
                    'description': description,
                    'quantity': quantity,
                    'unit_price': unit_price,
                    'line_total': line_total,
                    'original_line': line,
                })

        return items

    def _extract_from_amount_pattern(self) -> List[Dict[str, any]]:
        """
        Extract line items by finding lines with amounts.

        Returns:
            List of line item dictionaries
        """
        items = []

        for line in self.lines:
            # Skip header-like lines
            if re.search(r'(description|qty|price|amount|total)', line.lower()):
                continue

            # Skip total/tax/shipping lines
            if re.search(r'(sub)?total|tax|shipping|discount|balance|due', line.lower()):
                continue

            amounts = self.extract_amounts(line)
            if not amounts:
                continue

            # Extract description (non-numeric text)
            description = re.sub(self.AMOUNT_PATTERN, '', line).strip()
            description = re.sub(r'^\d+[\.\)]\s*', '', description)  # Remove numbering
            description = description.strip()

            if description and len(description) > 3:  # Meaningful description
                line_total = float(amounts[-1][1])  # Last amount is usually the total

                items.append({
                    'description': description,
                    'quantity': 1,
                    'unit_price': line_total,
                    'line_total': line_total,
                    'original_line': line,
                })

        return items

    def extract_metadata(self) -> Dict[str, any]:
        """
        Extract invoice metadata (invoice number, date, vendor, etc.).

        Returns:
            Dictionary with metadata
        """
        metadata = {
            'invoice_number': None,
            'invoice_date': None,
            'vendor_name': None,
            'customer_name': None,
        }

        # Extract invoice number
        inv_patterns = [
            r'invoice\s*#?\s*[:\-]?\s*([A-Z0-9\-]+)',
            r'inv\s*#?\s*[:\-]?\s*([A-Z0-9\-]+)',
            r'bill\s*#?\s*[:\-]?\s*([A-Z0-9\-]+)',
        ]

        for line in self.lines[:20]:  # Check first 20 lines
            for pattern in inv_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    metadata['invoice_number'] = match.group(1)
                    break
            if metadata['invoice_number']:
                break

        # Extract date patterns
        date_patterns = [
            r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b',
            r'\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b',
            r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2},?\s+\d{4}\b',
        ]

        for line in self.lines[:20]:
            for pattern in date_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    metadata['invoice_date'] = match.group(1)
                    break
            if metadata['invoice_date']:
                break

        return metadata

    def parse_invoice(self) -> Dict[str, any]:
        """
        Parse complete invoice (line items, total, metadata).

        Returns:
            Dictionary with complete invoice data
        """
        logger.info("Starting invoice parsing")

        result = {
            'metadata': self.extract_metadata(),
            'line_items': self.extract_line_items(),
            'total': self.extract_total(),
            'parsing_timestamp': datetime.now().isoformat(),
        }

        # Calculate summary statistics
        if result['line_items']:
            calculated_total = sum(item['line_total'] for item in result['line_items'])
            result['calculated_subtotal'] = calculated_total

            # Check if calculated total matches extracted total
            if result['total']:
                extracted_total = result['total']['amount']
                diff = abs(calculated_total - extracted_total)
                result['total_match'] = diff < 0.01  # Allow 1 cent difference
                result['total_difference'] = diff

        logger.info(
            f"Parsing complete: {len(result['line_items'])} items, "
            f"total: {result['total']['amount'] if result['total'] else 'N/A'}"
        )

        return result
