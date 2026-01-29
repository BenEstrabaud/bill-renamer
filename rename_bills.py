#!/usr/bin/env python3
"""Rename bill PDFs based on their content: <Type>_YY-MM-DD.pdf"""

import pdfplumber
import os
import re
import sys
from datetime import datetime

BILLS_DIR = os.path.dirname(os.path.abspath(__file__))

MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}


def extract_info(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        text = pdf.pages[0].extract_text() or ""

    # Extract tariff type (e.g. "Tariff Gas", "Tariff Electricity")
    tariff_match = re.search(r"Tariff\s+(\w+)", text)
    if not tariff_match:
        return None, None
    bill_type = tariff_match.group(1)

    # Extract date: "DateofthisBill 24November2025" or "Date of this Bill 24 November 2025"
    date_match = re.search(
        r"Date\s*of\s*(?:this\s*)?Bill\s*(\d{1,2})\s*([A-Za-z]+)\s*(\d{4})", text
    )
    if not date_match:
        return bill_type, None
    day, month_str, year = date_match.groups()
    month = MONTHS.get(month_str.lower())
    if not month:
        return bill_type, None
    bill_date = datetime(int(year), month, int(day))

    return bill_type, bill_date


def main():
    dry_run = "--dry-run" in sys.argv

    pdf_files = [f for f in os.listdir(BILLS_DIR) if f.lower().endswith(".pdf")]
    if not pdf_files:
        print("No PDF files found.")
        return

    used_names = set()
    for filename in sorted(pdf_files):
        filepath = os.path.join(BILLS_DIR, filename)
        try:
            bill_type, bill_date = extract_info(filepath)
        except Exception as e:
            print(f"SKIP  {filename}  (error: {e})")
            continue

        if not bill_type or not bill_date:
            print(f"SKIP  {filename}  (could not extract type/date)")
            continue

        new_name = f"{bill_type}_{bill_date.strftime('%y-%m-%d')}.pdf"

        # Handle duplicates by appending a suffix
        base_name = new_name
        counter = 2
        while new_name in used_names:
            new_name = base_name.replace(".pdf", f"_{counter}.pdf")
            counter += 1
        used_names.add(new_name)

        new_path = os.path.join(BILLS_DIR, new_name)

        if dry_run:
            print(f"WOULD RENAME  {filename}  ->  {new_name}")
        else:
            os.rename(filepath, new_path)
            print(f"RENAMED  {filename}  ->  {new_name}")


if __name__ == "__main__":
    main()
