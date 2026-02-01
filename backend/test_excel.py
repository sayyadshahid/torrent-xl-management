from services.excel_processor import update_excel_with_sales
import json
import shutil

# Make a copy of the Excel file to avoid messing up the original during test
original_excel = "../R1 Jan-26 Pune.xlsx"
test_excel = "test_output.xlsx"
shutil.copy(original_excel, test_excel)

# Mock data based on PDF extraction result
pdf_data = {
    "owner_name": "AJIT MEDICALS",
    "products": [
        {"name": "AZULIX 0.5 MF TAB", "sale": 39.0, "stock": 27.0},
        {"name": "Non Existent Product", "sale": 100.0, "stock": 100.0}
    ]
}

try:
    print("Updating Excel...")
    result = update_excel_with_sales(test_excel, pdf_data)
    print(json.dumps(result, indent=2))
except Exception as e:
    print(f"Error: {e}")
