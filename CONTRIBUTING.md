# Contributing to AI-Assisted Invoice PDF Parser

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/Python-AI-Invoice-PDF-Parser.git`
3. Create a virtual environment: `python3 -m venv venv`
4. Activate it: `source venv/bin/activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Create a feature branch: `git checkout -b feature-name`

## Development Guidelines

### Code Style

- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and modular
- Maximum line length: 100 characters

### Documentation

- Update README.md if adding new features
- Add docstrings following Google style format:
  ```python
  def function_name(param1: str, param2: int) -> bool:
      """
      Brief description.

      Args:
          param1: Description of param1
          param2: Description of param2

      Returns:
          Description of return value
      """
  ```

### Testing

When adding new features:
1. Test with various invoice formats
2. Test error cases
3. Verify JSON and Excel outputs
4. Test with both digital and scanned PDFs (if applicable)

### Commit Messages

Use clear, descriptive commit messages:
- `Add feature: Description of feature`
- `Fix bug: Description of bug fix`
- `Update docs: Description of documentation change`
- `Refactor: Description of refactoring`

## Areas for Contribution

### High Priority

- **Additional Invoice Formats**: Support for more vendor-specific layouts
- **AI/ML Integration**: Integration with LayoutLM or similar models
- **Table Extraction**: Improved table detection and parsing
- **Testing**: Unit tests and integration tests
- **Documentation**: More examples and tutorials

### Nice to Have

- **CSV Export**: Add CSV export functionality
- **Database Export**: Export to SQLite or PostgreSQL
- **Web Interface**: Simple web UI for uploading and parsing
- **API Wrapper**: REST API wrapper
- **Multi-language Support**: OCR support for non-English invoices

## Extending the Parser

### Adding New Field Extractors

To add extraction for custom fields:

1. Edit `invoice_parser/line_item_parser.py`
2. Add your extraction method to the `LineItemParser` class
3. Update `extract_metadata()` or create a new method
4. Document the new field in README.md

Example:
```python
def extract_purchase_order(self) -> Optional[str]:
    """Extract purchase order number."""
    pattern = r'P\.?O\.?\s*#?\s*[:\-]?\s*([A-Z0-9\-]+)'
    for line in self.lines:
        match = re.search(pattern, line, re.IGNORECASE)
        if match:
            return match.group(1)
    return None
```

### Adding Export Formats

To add a new export format:

1. Create a new exporter class in `invoice_parser/exporters.py`
2. Follow the pattern of existing exporters
3. Add to `__init__.py` exports
4. Update main.py to support the new format
5. Document in README.md

Example:
```python
class CSVExporter:
    """Export invoice data to CSV format."""

    @staticmethod
    def export(data: Dict, output_path: str) -> None:
        """Export to CSV."""
        import csv
        with open(output_path, 'w', newline='') as f:
            writer = csv.writer(f)
            # Implementation
```

## Pull Request Process

1. Update documentation for any new features
2. Test your changes thoroughly
3. Update CHANGELOG.md if applicable
4. Submit pull request with clear description
5. Link any related issues

### PR Description Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Refactoring

## Testing
Describe testing performed

## Checklist
- [ ] Code follows project style
- [ ] Documentation updated
- [ ] Tested with sample invoices
- [ ] No breaking changes (or documented)
```

## Code Review

All submissions require review. We'll look for:
- Code quality and style
- Test coverage
- Documentation
- Performance impact
- Backward compatibility

## Questions?

Open an issue for:
- Feature requests
- Bug reports
- Implementation questions
- General discussion

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.
