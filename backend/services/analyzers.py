"""
Document analyzers for Word, Excel, and PDF files.
"""
import json
from typing import Optional
from pathlib import Path
import openpyxl
from openpyxl.utils import get_column_letter
import pandas as pd
from docx import Document as DocxDocument
from docx.table import Table as DocxTable
import fitz  # PyMuPDF


# Keywords to detect total/sum rows
SUM_KEYWORDS = {"sum", "total", "grand total", "subtotal", "net total", "overall"}


def _is_sum_row(text: str) -> bool:
    """Check if text contains any sum-related keywords"""
    text_lower = text.lower().strip()
    return any(keyword in text_lower for keyword in SUM_KEYWORDS)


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
    column_analysis = {}

    try:
        # Extract table data
        rows = []
        for row in table.rows:
            row_data = []
            for cell in row.cells:
                row_data.append(cell.text.strip())
            rows.append(row_data)

        if not rows or len(rows) < 3:
            return {
                "table_index": table_idx,
                "has_errors": False,
                "column_sums": {},
                "errors": ["Table too small to analyze"],
            }

        # Find the sum row using keywords
        sum_row_idx = None
        for idx, row in enumerate(rows):
            if any(_is_sum_row(cell) for cell in row):
                sum_row_idx = idx
                break

        if sum_row_idx is None:
            return {
                "table_index": table_idx,
                "has_errors": False,
                "column_sums": {},
                "errors": ["No sum/total row found in table"],
            }

        # Analyze each column
        num_cols = len(rows[0])
        for col_idx in range(num_cols):
            col_header = rows[0][col_idx] if col_idx < len(rows[0]) else f"Col{col_idx}"
            
            # Extract numeric values (excluding header and sum row)
            col_data = []
            for row_idx in range(1, len(rows)):
                if row_idx == sum_row_idx:
                    continue
                try:
                    val = float(rows[row_idx][col_idx])
                    col_data.append(val)
                except (ValueError, IndexError):
                    pass

            if col_data:
                calculated_sum = sum(col_data)
                
                # Get the stated sum from the Sum row
                try:
                    stated_sum = float(rows[sum_row_idx][col_idx])
                except (ValueError, IndexError):
                    stated_sum = None

                column_analysis[col_header] = {
                    "calculated_sum": calculated_sum,
                    "stated_sum": stated_sum,
                    "is_correct": stated_sum == calculated_sum if stated_sum is not None else None,
                }

                # Flag if there's a mismatch
                if stated_sum is not None and stated_sum != calculated_sum:
                    errors.append(
                        f"Column '{col_header}': Expected {calculated_sum}, got {stated_sum}"
                    )

    except Exception as e:
        errors.append(str(e))

    return {
        "table_index": table_idx,
        "has_errors": len(errors) > 0,
        "column_sums": column_analysis,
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
    column_analysis = {}

    try:
        # Get all data from sheet
        max_row = sheet.max_row
        max_col = sheet.max_column

        if max_row < 3 or max_col < 1:
            return [{
                "table_index": sheet_idx,
                "has_errors": False,
                "column_sums": {},
                "errors": ["Sheet too small to analyze"],
            }]

        # Find the sum row using keywords
        sum_row_idx = None
        for row_idx in range(1, max_row + 1):
            first_cell = sheet.cell(row_idx, 1).value
            if first_cell and _is_sum_row(str(first_cell)):
                sum_row_idx = row_idx
                break

        if sum_row_idx is None:
            return [{
                "table_index": sheet_idx,
                "has_errors": False,
                "column_sums": {},
                "errors": ["No sum/total row found"],
            }]

        # Analyze each column
        for col_idx in range(1, max_col + 1):
            col_header = sheet.cell(1, col_idx).value or f"Col{col_idx}"
            col_data = []

            # Extract numeric values (excluding header and sum row)
            for row_idx in range(2, max_row + 1):
                if row_idx == sum_row_idx:
                    continue
                cell_val = sheet.cell(row_idx, col_idx).value
                if isinstance(cell_val, (int, float)):
                    col_data.append(cell_val)

            if col_data:
                calculated_sum = sum(col_data)
                stated_sum = sheet.cell(sum_row_idx, col_idx).value
                
                if isinstance(stated_sum, (int, float)):
                    column_analysis[str(col_header)] = {
                        "calculated_sum": calculated_sum,
                        "stated_sum": stated_sum,
                        "is_correct": stated_sum == calculated_sum,
                    }
                    
                    if stated_sum != calculated_sum:
                        errors.append(
                            f"Column '{col_header}': Expected {calculated_sum}, got {stated_sum}"
                        )

    except Exception as e:
        errors.append(str(e))

    tables_analysis.append({
        "table_index": sheet_idx,
        "has_errors": len(errors) > 0,
        "column_sums": column_analysis,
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
    column_analysis = {}

    try:
        rows = table.extract()
        if not rows or len(rows) < 3:
            return {
                "table_index": f"p{page_idx}_t{table_idx}",
                "has_errors": False,
                "column_sums": {},
                "errors": ["Table too small"],
            }

        # Find the "Sum" row (case-insensitive)
        sum_row_idx = None
        for idx, row in enumerate(rows):
            if any(_is_sum_row(str(cell)) for cell in row):
                sum_row_idx = idx
                break

        if sum_row_idx is None:
            return {
                "table_index": f"p{page_idx}_t{table_idx}",
                "has_errors": False,
                "column_sums": {},
                "errors": ["No sum/total row found"],
            }

        # Extract numeric columns and check sums
        num_cols = len(rows[0])
        for col_idx in range(num_cols):
            col_data = []
            col_name = str(rows[0][col_idx]) if col_idx < len(rows[0]) else f"Col{col_idx}"
            
            for row_idx in range(1, len(rows)):
                if row_idx == sum_row_idx:
                    continue
                try:
                    val = float(str(rows[row_idx][col_idx]).replace(",", ""))
                    col_data.append(val)
                except (ValueError, IndexError, AttributeError):
                    pass

            if col_data:
                calculated_sum = sum(col_data)
                try:
                    stated_sum = float(str(rows[sum_row_idx][col_idx]).replace(",", ""))
                except (ValueError, IndexError, AttributeError):
                    stated_sum = None

                column_analysis[col_name] = {
                    "calculated_sum": calculated_sum,
                    "stated_sum": stated_sum,
                    "is_correct": stated_sum == calculated_sum if stated_sum is not None else None,
                }

                if stated_sum is not None and stated_sum != calculated_sum:
                    errors.append(
                        f"Column '{col_name}': Expected {calculated_sum}, got {stated_sum}"
                    )

    except Exception as e:
        errors.append(str(e))

    return {
        "table_index": f"p{page_idx}_t{table_idx}",
        "has_errors": len(errors) > 0,
        "column_sums": column_analysis,
        "errors": errors,
    }
