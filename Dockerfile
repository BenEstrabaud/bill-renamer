FROM python:3.13-slim

RUN pip install --no-cache-dir pdfplumber

WORKDIR /bills
COPY rename_bills.py .

ENTRYPOINT ["python3", "rename_bills.py"]
