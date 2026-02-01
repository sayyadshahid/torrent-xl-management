from services.pdf_parser import extract_data_from_pdf
import json
import pdfplumber

file_path = "test.pdf"

print("--- RAW TEXT ---")
with pdfplumber.open(file_path) as pdf:
    print(pdf.pages[0].extract_text())
    print("--- RAW TABLES ---")
    for page in pdf.pages:
        for table in page.extract_tables():
            for row in table:
                print(row)

print("--- EXTRACTION RESULT ---")
data = extract_data_from_pdf(file_path)
print(json.dumps(data, indent=2))
