import openpyxl
from openpyxl.utils import get_column_letter
import re

def update_excel_with_sales(excel_path: str, pdf_data: dict, output_path: str = None):
    """
    Updates the Excel file with sales and stock data for the given owner.
    """
    wb = openpyxl.load_workbook(excel_path)
    ws = wb.active  # Assume first sheet
    
    owner_name = pdf_data.get("owner_name")
    products = pdf_data.get("products", [])
    
    if not owner_name:
        raise ValueError("No owner name found in PDF data")

    # 1. Find the Owner Column
    # Search in first few rows (e.g. 1-3)
    owner_col_index = -1
    
    # We look for partial match or loose match
    # normalization helper
    def normalize(text):
        return str(text).strip().upper().replace(" ", "")

    target_owner = normalize(owner_name)
    
    found = False
    for row_idx in range(1, 4): # Check first 3 rows
        for col_idx, cell in enumerate(ws[row_idx], 1):
            if cell.value:
                cell_val = normalize(cell.value)
                # Check for substring match (e.g. "AJITMEDICALS" in "AJIT" or vice versa)
                # Screenshot shows "AJIT MEDICALS" in PDF, maybe "AJIT" in Excel
                if target_owner in cell_val or cell_val in target_owner:
                    owner_col_index = col_idx
                    found = True
                    break
        if found:
            break
            
    if owner_col_index == -1:
        raise ValueError(f"Owner '{owner_name}' not found in Excel columns")

    # Assuming SALES is at owner_col_index and STOCK is at owner_col_index + 1
    # Check headers directly below if possible (Row + 1) to be safe?
    # Screenshot: Header "ANAND MED" at row 2. "SALES" | "STOCK" at row 3.
    # So if we found owner at row 2, col X.
    # We assume X is Sales, X+1 is Stock.
    
    sales_col = owner_col_index
    stock_col = owner_col_index + 1
    
    # 2. Iterate Product Rows
    # Screenshot shows products start around row 4.
    # We will verify "Product Name" header.
    
    product_col_index = -1
    start_row = -1
    
    # Find "Product Name" column
    for row_idx in range(1, 6):
        for col_idx, cell in enumerate(ws[row_idx], 1):
            if cell.value and "PRODUCT NAME" in str(cell.value).upper():
                product_col_index = col_idx
                start_row = row_idx + 1
                break
        if start_row != -1:
            break
            
    if product_col_index == -1:
        # Fallback to column B (index 2) if not found
        product_col_index = 2
        start_row = 4

    # Create a list of Excel products with their row indices
    excel_products = []
    for row in range(start_row, ws.max_row + 1):
        product_cell = ws.cell(row=row, column=product_col_index)
        product_value = product_cell.value
        if product_value:
            # aggressive normalization: alphanumeric only
            norm_val = re.sub(r'[^A-Z0-9]', '', str(product_value).upper())
            excel_products.append({
                "row": row,
                "original": str(product_value),
                "normalized": norm_val
            })
            
    updates_count = 0
    unmatched_products = []
    
    for pdf_prod in products:
        pdf_name = pdf_prod["name"]
        pdf_norm = re.sub(r'[^A-Z0-9]', '', str(pdf_name).upper())
        
        match_row = -1
        
        # Strategy 1: Exact Match of Normalize
        for ep in excel_products:
            if pdf_norm == ep["normalized"]:
                match_row = ep["row"]
                break
        
        # Strategy 2: PDF name is substring of Excel name
        if match_row == -1:
            for ep in excel_products:
                if pdf_norm in ep["normalized"]:
                    match_row = ep["row"]
                    break
                    
        # Strategy 3: Excel name is substring of PDF name
        if match_row == -1:
            for ep in excel_products:
                if ep["normalized"] in pdf_norm and len(ep["normalized"]) > 5:
                    match_row = ep["row"]
                    break

        if match_row != -1:
            # Update Sales
            ws.cell(row=match_row, column=sales_col).value = pdf_prod["sale"]
            # Update Stock
            ws.cell(row=match_row, column=stock_col).value = pdf_prod["stock"]
            updates_count += 1
        else:
            unmatched_products.append(pdf_name)

    save_path = output_path if output_path else excel_path
    wb.save(save_path)
    
    return {
        "status": "success",
        "owner": owner_name,
        "updates": updates_count,
        "unmatched": unmatched_products,
        "output_file": save_path
    }

    save_path = output_path if output_path else excel_path
    wb.save(save_path)
    
    return {
        "status": "success",
        "owner": owner_name,
        "updates": updates_count,
        "output_file": save_path
    }
