#!/usr/bin/env python3
"""Rename bill PDFs based on their content: <Type>_YY-MM-DD.pdf"""

import argparse
import pdfplumber
import os
import re
from datetime import datetime

MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}


def parse_month_date(day, month_str, year):
    month = MONTHS.get(month_str.lower())
    if not month:
        return None
    return datetime(int(year), month, int(day))


def extract_energia(text):
    """Energia-style bills: 'Tariff Gas' / 'Tariff Electricity' + 'Date of this Bill'."""
    tariff_match = re.search(r"Tariff\s+(\w+)", text)
    if not tariff_match:
        return None, None
    bill_type = tariff_match.group(1)

    date_match = re.search(
        r"Date\s*of\s*(?:this\s*)?Bill\s*(\d{1,2})\s*([A-Za-z]+)\s*(\d{4})", text
    )
    if not date_match:
        return bill_type, None
    day, month_str, year = date_match.groups()
    return bill_type, parse_month_date(day, month_str, year)


def extract_vodafone(text):
    """Vodafone broadband bills: 'Vodafone' + 'Bill issue date'."""
    if "Vodafone" not in text:
        return None, None

    bill_type = "Broadband"

    date_match = re.search(
        r"Bill issue date:\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", text
    )
    if not date_match:
        return bill_type, None
    day, month_str, year = date_match.groups()
    return bill_type, parse_month_date(day, month_str, year)


EXTRACTORS = [extract_energia, extract_vodafone]


def extract_info(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        text = pdf.pages[0].extract_text() or ""

    for extractor in EXTRACTORS:
        bill_type, bill_date = extractor(text)
        if bill_type:
            return bill_type, bill_date

    return None, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory containing the bill PDFs (default: current directory)",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Preview renames without applying them"
    )
    args = parser.parse_args()

    bills_dir = os.path.abspath(args.directory)
    if not os.path.isdir(bills_dir):
        print(f"Not a directory: {bills_dir}")
        return

    dry_run = args.dry_run

    pdf_files = [f for f in os.listdir(bills_dir) if f.lower().endswith(".pdf")]
    if not pdf_files:
        print("No PDF files found.")
        return

    used_names = set()
    for filename in sorted(pdf_files):
        filepath = os.path.join(bills_dir, filename)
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

        new_path = os.path.join(bills_dir, new_name)

        if dry_run:
            print(f"WOULD RENAME  {filename}  ->  {new_name}")
        else:
            os.rename(filepath, new_path)
            print(f"RENAMED  {filename}  ->  {new_name}")


if __name__ == "__main__":
    main()
