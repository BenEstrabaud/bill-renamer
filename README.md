# Bill Renamer

A Python script that renames PDF bills based on their content, extracting the bill type and date from the document text.

Files are renamed to: `<Type>_YY-MM-DD.pdf` (e.g. `Gas_25-11-24.pdf`, `Electricity_25-03-31.pdf`).

## Supported Providers

- **Energia** — parses the "Tariff" field (e.g. Gas, Electricity) and the "Date of this Bill" field from the first page of each PDF.
- **Vodafone** (broadband) — parses the "Bill issue date" field from the first page of each PDF; bills are named `Broadband_YY-MM-DD.pdf`.

Other providers may work if their bills follow a similar format, but are untested.

## Usage (Docker)

Build the image once:

```bash
docker build -t bill-renamer .
```

Then run it from the directory containing your PDFs:

```bash
# Preview what will be renamed
docker run --rm -v "$PWD":/bills bill-renamer --dry-run

# Rename for real
docker run --rm -v "$PWD":/bills bill-renamer
```

## Usage (without Docker)

Requires Python 3 and [pdfplumber](https://github.com/jsvine/pdfplumber):

```bash
pip install pdfplumber

# Preview what will be renamed (defaults to the current directory)
python3 rename_bills.py --dry-run

# Rename for real
python3 rename_bills.py

# Point it at a different directory instead of the current one
python3 rename_bills.py --dry-run /path/to/bills
python3 rename_bills.py /path/to/bills
```

Duplicate dates for the same bill type are handled with a suffix (`Gas_25-11-24_2.pdf`).
