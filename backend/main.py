from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import shutil
import os
import uuid
from services.pdf_parser import extract_data_from_pdf
from services.excel_processor import update_excel_with_sales

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

@app.get("/")
def read_root():
    return {"message": "PDF to Excel Automation API"}

@app.post("/process")
async def process_files(pdf_file: UploadFile = File(...), excel_file: UploadFile = File(...)):
    try:
        # Generate unique ID for this request
        request_id = str(uuid.uuid4())
        
        pdf_path = os.path.join(UPLOAD_DIR, f"{request_id}_{pdf_file.filename}")
        excel_path = os.path.join(UPLOAD_DIR, f"{request_id}_{excel_file.filename}")
        output_path = os.path.join(OUTPUT_DIR, f"updated_{excel_file.filename}")
        
        # Save uploaded files
        with open(pdf_path, "wb") as buffer:
            shutil.copyfileobj(pdf_file.file, buffer)
            
        with open(excel_path, "wb") as buffer:
            shutil.copyfileobj(excel_file.file, buffer)
            
        # 1. Parse PDF
        pdf_data = extract_data_from_pdf(pdf_path)
        
        if not pdf_data.get("owner_name"):
            return {"status": "error", "message": "Could not extract Owner Name from PDF"}
            
        if not pdf_data.get("products"):
             return {"status": "error", "message": "No products extracted from PDF"}

        # 2. Update Excel
        try:
            result = update_excel_with_sales(excel_path, pdf_data, output_path=output_path)
        except ValueError as e:
            return {"status": "error", "message": str(e)}
        except Exception as e:
            return {"status": "error", "message": f"Excel processing error: {str(e)}"}
            
        # Return result summary (Frontend can then request download)
        # Or return file directly?
        # Returning summary is better for UI feedback.
        return {
            "status": "success",
            "owner": result["owner"],
            "updates": result["updates"],
            "unmatched": result.get("unmatched", []),
            "download_url": f"/download/{os.path.basename(output_path)}"
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        # Cleanup input files if needed? 
        # For now keep them for debugging
        pass

@app.get("/download/{filename}")
async def download_file(filename: str):
    file_path = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, filename=filename)
    return {"error": "File not found"}
