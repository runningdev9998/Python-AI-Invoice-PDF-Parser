"""
Utility Functions
Helper functions for invoice processing.
"""

import logging
from pathlib import Path
from typing import List, Union

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def find_pdf_files(directory: Union[str, Path]) -> List[Path]:
    """
    Find all PDF files in a directory.

    Args:
        directory: Directory path to search

    Returns:
        List of PDF file paths
    """
    dir_path = Path(directory)

    if not dir_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    if not dir_path.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    pdf_files = list(dir_path.glob('*.pdf'))
    pdf_files.extend(dir_path.glob('*.PDF'))

    logger.info(f"Found {len(pdf_files)} PDF files in {directory}")
    return sorted(pdf_files)


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe file system operations.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')

    # Remove leading/trailing spaces and dots
    filename = filename.strip('. ')

    return filename


def format_currency(amount: float, currency: str = '$') -> str:
    """
    Format amount as currency string.

    Args:
        amount: Numeric amount
        currency: Currency symbol

    Returns:
        Formatted currency string
    """
    return f"{currency}{amount:,.2f}"


def calculate_accuracy_score(parsed_data: dict) -> float:
    """
    Calculate confidence score for parsed invoice data.

    Args:
        parsed_data: Parsed invoice dictionary

    Returns:
        Accuracy score (0-1)
    """
    score = 0.0
    max_score = 0.0

    # Metadata completeness (30% weight)
    metadata = parsed_data.get('metadata', {})
    metadata_fields = ['invoice_number', 'invoice_date', 'vendor_name']
    metadata_score = sum(1 for field in metadata_fields if metadata.get(field)) / len(metadata_fields)
    score += metadata_score * 0.3
    max_score += 0.3

    # Line items extracted (40% weight)
    line_items = parsed_data.get('line_items', [])
    if line_items:
        score += 0.4
    max_score += 0.4

    # Total extracted (30% weight)
    total = parsed_data.get('total')
    if total:
        total_confidence = total.get('confidence', 0.5)
        score += total_confidence * 0.3
    max_score += 0.3

    return score / max_score if max_score > 0 else 0.0


def validate_invoice_data(data: dict) -> List[str]:
    """
    Validate parsed invoice data and return list of issues.

    Args:
        data: Parsed invoice dictionary

    Returns:
        List of validation issues (empty if valid)
    """
    issues = []

    # Check for total
    if not data.get('total'):
        issues.append("No total amount found")

    # Check for line items
    if not data.get('line_items'):
        issues.append("No line items found")

    # Check total consistency
    if data.get('total') and data.get('line_items'):
        calculated = data.get('calculated_subtotal', 0)
        extracted = data['total']['amount']

        if not data.get('total_match', True):
            diff = data.get('total_difference', 0)
            if diff > 1.00:  # More than $1 difference
                issues.append(
                    f"Total mismatch: calculated ${calculated:.2f}, "
                    f"extracted ${extracted:.2f} (diff: ${diff:.2f})"
                )

    # Check metadata
    metadata = data.get('metadata', {})
    if not metadata.get('invoice_number'):
        issues.append("Invoice number not found")

    if not metadata.get('invoice_date'):
        issues.append("Invoice date not found")

    return issues
