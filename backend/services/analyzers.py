"""
Document analyzers for Word, Excel, and PDF files.
"""
import json
from typing import Optional
from pathlib import Path
import openpyxl
from openpyxl.utils import get_column_letter
import pandas as pd
from docx.table import Table as DocxTable
from docx.document import Document as DocxDocument
import fitz  # PyMuPDF


def analyze_docx(file_path: str) -> dict:
    """
    Analyze a .docx file for table calculations.
    Checks vertical column sums.
    """
    try:
        doc = DocxDocument(file_path)
        tables_analysis = []

        for table_idx, table in enumerate(doc.tables):
            analysis = _analyze_docx_table(table, table_idx)
            tables_analysis.append(analysis)

        return {
            "status": "completed",
            "tables": tables_analysis,
            "error_message": None,
        }
    except Exception as e:
        return {
            "status": "failed",
            "tables": [],
            "error_message": f"Error analyzing DOCX: {str(e)}",
        }


def _analyze_docx_table(table: DocxTable, table_idx: int) -> dict:
    """Analyze a single Word table for column sum errors"""
    errors = []
    column_sums = {}

    try:
        # Extract table data
        rows = []
        for row in table.rows:
            row_data = []
            for cell in row.cells:
                row_data.append(cell.text.strip())
            rows.append(row_data)

        if not rows or len(rows) < 2:
            return {
                "table_index": table_idx,
                "has_errors": False,
                "column_sums": {},
                "errors": ["Table too small to analyze"],
            }

        # Try to extract numeric columns
        num_cols = len(rows[0])
        for col_idx in range(num_cols):
            col_data = []
            for row_idx in range(1, len(rows)):  # Skip header
                try:
                    val = float(rows[row_idx][col_idx])
                    col_data.append(val)
                except (ValueError, IndexError):
                    pass

            if col_data:
                col_sum = sum(col_data)
                col_name = rows[0][col_idx] if col_idx < len(rows[0]) else f"Col{col_idx}"
                column_sums[col_name] = col_sum

    except Exception as e:
        errors.append(str(e))

    return {
        "table_index": table_idx,
        "has_errors": len(errors) > 0,
        "column_sums": column_sums,
        "errors": errors,
    }


def analyze_xlsx(file_path: str) -> dict:
    """
    Analyze an .xlsx file for table calculations.
    Checks column sums in all sheets.
    """
    try:
        workbook = openpyxl.load_workbook(file_path, data_only=True)
        tables_analysis = []

        for sheet_idx, sheet_name in enumerate(workbook.sheetnames):
            sheet = workbook[sheet_name]
            analysis = _analyze_xlsx_sheet(sheet, sheet_idx, sheet_name)
            tables_analysis.extend(analysis)

        return {
            "status": "completed",
            "tables": tables_analysis,
            "error_message": None,
        }
    except Exception as e:
        return {
            "status": "failed",
            "tables": [],
            "error_message": f"Error analyzing XLSX: {str(e)}",
        }


def _analyze_xlsx_sheet(sheet, sheet_idx: int, sheet_name: str) -> list[dict]:
    """Analyze an Excel sheet for numeric columns and their sums"""
    tables_analysis = []
    errors = []
    column_sums = {}

    try:
        # Get all data from sheet
        max_row = sheet.max_row
        max_col = sheet.max_column

        if max_row < 2 or max_col < 1:
            return [{
                "table_index": sheet_idx,
                "has_errors": False,
                "column_sums": {},
                "errors": ["Sheet empty or too small"],
            }]

        # Analyze each column
        for col_idx in range(1, max_col + 1):
            col_data = []
            col_header = sheet.cell(1, col_idx).value or f"Col{col_idx}"

            for row_idx in range(2, max_row + 1):
                cell_val = sheet.cell(row_idx, col_idx).value
                if isinstance(cell_val, (int, float)):
                    col_data.append(cell_val)

            if col_data:
                col_sum = sum(col_data)
                column_sums[str(col_header)] = col_sum

    except Exception as e:
        errors.append(str(e))

    tables_analysis.append({
        "table_index": sheet_idx,
        "has_errors": len(errors) > 0,
        "column_sums": column_sums,
        "errors": errors,
    })

    return tables_analysis


def analyze_pdf(file_path: str) -> dict:
    """
    Analyze a PDF file for tables (best-effort).
    Uses PyMuPDF for basic table extraction.
    """
    try:
        doc = fitz.open(file_path)
        tables_analysis = []

        for page_idx, page in enumerate(doc):
            # Extract tables from page
            tables = page.find_tables()
            if tables:
                for table_idx, table in enumerate(tables.tables):
                    analysis = _analyze_pdf_table(table, page_idx, table_idx)
                    tables_analysis.append(analysis)

        if not tables_analysis:
            tables_analysis.append({
                "table_index": 0,
                "has_errors": False,
                "column_sums": {},
                "errors": ["No tables found in PDF"],
            })

        return {
            "status": "completed",
            "tables": tables_analysis,
            "error_message": None,
        }
    except Exception as e:
        return {
            "status": "failed",
            "tables": [],
            "error_message": f"Error analyzing PDF: {str(e)}",
        }


def _analyze_pdf_table(table, page_idx: int, table_idx: int) -> dict:
    """Analyze a single PDF table (best-effort)"""
    errors = []
    column_sums = {}

    try:
        rows = table.extract()
        if not rows or len(rows) < 2:
            return {
                "table_index": f"p{page_idx}_t{table_idx}",
                "has_errors": False,
                "column_sums": {},
                "errors": ["Table too small"],
            }

        # Try to extract numeric columns
        num_cols = len(rows[0])
        for col_idx in range(num_cols):
            col_data = []
            for row_idx in range(1, len(rows)):
                try:
                    val = float(str(rows[row_idx][col_idx]).replace(",", ""))
                    col_data.append(val)
                except (ValueError, IndexError, AttributeError):
                    pass

            if col_data:
                col_sum = sum(col_data)
                col_name = str(rows[0][col_idx]) if col_idx < len(rows[0]) else f"Col{col_idx}"
                column_sums[col_name] = col_sum

    except Exception as e:
        errors.append(str(e))

    return {
        "table_index": f"p{page_idx}_t{table_idx}",
        "has_errors": len(errors) > 0,
        "column_sums": column_sums,
        "errors": errors,
    }
