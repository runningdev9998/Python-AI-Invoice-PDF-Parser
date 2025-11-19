"""
Setup script for AI-Assisted Invoice PDF Parser.
Allows installation as a package: pip install -e .
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="invoice-pdf-parser",
    version="1.0.0",
    author="Invoice Parser Team",
    description="AI-assisted tool for extracting line items and totals from PDF invoices",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/Python-AI-Invoice-PDF-Parser",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Office/Business :: Financial",
        "Topic :: Text Processing",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pdfplumber>=0.11.0",
        "PyPDF2>=3.0.0",
        "pytesseract>=0.3.10",
        "pdf2image>=1.17.0",
        "Pillow>=10.0.0",
        "openpyxl>=3.1.0",
        "python-dateutil>=2.8.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
            "mypy>=0.950",
        ],
        "ai": [
            "transformers>=4.30.0",
            "torch>=2.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "invoice-parser=main:main",
        ],
    },
    include_package_data=True,
    keywords="invoice pdf parser ocr extraction automation",
)
