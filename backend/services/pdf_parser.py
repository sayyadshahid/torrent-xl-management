import pdfplumber
import re

def extract_data_from_pdf(pdf_path: str):
    """
    Extracts Slip Owner Name and a list of products with their Sales and Stock (Closing) quantities.
    Uses text extraction as fallback for table extraction.
    """
    data = {
        "owner_name": None,
        "products": []
    }

    with pdfplumber.open(pdf_path) as pdf:
        first_page = pdf.pages[0]
        text = first_page.extract_text()
        
        lines = text.split('\n')
        
        # 1. Extract Owner Name
        # Skip "Stock and Sale" if it's the first line
        for line in lines[:5]: # Check first 5 lines
            clean = line.strip()
            if not clean:
                continue
            if "STOCK AND SALE" in clean.upper():
                continue
            # Assume the first non-empty line that isn't the title is the owner
            # Heuristic: Uppercase, usually short-ish
            if clean:
                data["owner_name"] = clean
                break
        
        # 2. Extract Data Rows via Text Analysis
        all_text = ""
        for page in pdf.pages:
            all_text += page.extract_text() + "\n"
        
        lines = all_text.split('\n')
        
        # Regex to match the end of the line which contains the numbers
        # We look for a sequence of numbers (int or decimal) at the end of the line.
        # Based on sample: ... 39 0 27 1791.20 1899.51 1209.06
        # Columns from end: StockVal, SaleVal, PurchVal, ClosingQty, GdOut, SaleQty ...
        # We need ClosingQty (3rd from last if we ignore values? No, let's count)
        # 1209.06 (StockVal) -> Index -1
        # 1899.51 (SaleVal) -> Index -2
        # 1791.20 (PurchVal) -> Index -3
        # 27 (ClosingQty) -> Index -4  <-- TARGET
        # 0 (GdOut) -> Index -5
        # 39 (SaleQty) -> Index -6     <-- TARGET
        
        # However, some columns might be missing or merged?
        # The sample seems consistent.
        # "AZULIX 0.5 MF TAB 10 26 40 0 66 39 0 27 1791.20 1899.51 1209.06"
        # Split tokens: [..., 10, 26, 40, 0, 66, 39, 0, 27, 1791.20, 1899.51, 1209.06]
        # Length of numeric part: 11 numbers after "TAB"? No.
        # 10 (Pack) is alphanumeric sometimes (15TAB).
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Skip headers
            if "Product" in line and "Pack" in line:
                continue
            if "Stock and Sale" in line:
                continue
            
            # Tokenize by whitespace
            parts = line.split()
            
            # We need at least enough parts to be a valid row
            if len(parts) < 8:
                continue
                
            # Determine where the numeric tail begins
            # We iterate from end to start
            # We expect at least specific number of numeric columns
            # Let's try to parse the last N tokens as numbers
            
            # Valid row check: last token is a number (Stock Value)
            # Sample: 1209.06
            try:
                float(parts[-1].replace(',', ''))
            except ValueError:
                # If last token isn't a number, maybe it's "Near Exp" text or empty?
                # Sample text line doesn't show Near Exp content.
                # If the line ends with text, skip it or adjust.
                continue

            # We need to find "Sale Qty" and "Closing Stock".
            # Map based on the screenshot columns:
            # -1: Stock Val
            # -2: Sale Val
            # -3: Purchase Val
            # -4: Closing (Stock Qty)
            # -5: Gd Out
            # -6: Sale (Sale Qty)
            
            # Risk: What if Purchase Val is missing? The header says "Purchase" so it exists.
            # Risk: What if values are 0? They are "0".
            
            try:
                stock_qty = parts[-4]
                sale_qty = parts[-6]
                
                # Validation: they should be integers/floats
                s_val = float(sale_qty)
                c_val = float(stock_qty)
                
                # Product Name is everything before the Pack column.
                # How to find Pack column?
                # Pack is the column before Op.
                # Op is parts[-10]?
                # Let's count back from -1.
                # -1: StockVal
                # -2: SaleVal
                # -3: PurchVal
                # -4: Closing
                # -5: GdOut
                # -6: SaleQty
                # -7: TotIn
                # -8: GdIn
                # -9: Pur
                # -10: Op
                # -11: Pack (e.g. 10, 15TAB)
                # Everything before -11 is Product Name.
                
                if len(parts) >= 12:
                    product_name_parts = parts[:-11]
                    product_name = " ".join(product_name_parts)
                    
                    data["products"].append({
                        "name": product_name,
                        "sale": s_val,
                        "stock": c_val
                    })
            except (ValueError, IndexError):
                continue

    return data
