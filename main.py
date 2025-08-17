from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from PyPDF2 import PdfReader, PdfWriter
import os
import tempfile
import uuid

app = FastAPI()

@app.post("/remove_first_page/")
async def remove_first_page(file: UploadFile = File(...)):
    # Check if the uploaded file is a PDF
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    # Generate a unique filename for the output
    output_filename = f"modified_{uuid.uuid4().hex}.pdf"
    output_path = os.path.join(tempfile.gettempdir(), output_filename)

    try:
        # Read the uploaded PDF
        pdf_reader = PdfReader(file.file)
        
        # Check if PDF has more than one page
        if len(pdf_reader.pages) <= 1:
            raise HTTPException(status_code=400, detail="PDF must have more than one page")

        # Create a PDF writer and add all pages except the first
        pdf_writer = PdfWriter()
        for page in pdf_reader.pages[1:]:
            pdf_writer.add_page(page)

        # Write the modified PDF to the output file
        with open(output_path, 'wb') as output_pdf:
            pdf_writer.write(output_pdf)

        # Return the modified PDF file
        return FileResponse(
            output_path,
            media_type='application/pdf',
            filename=f"modified_{file.filename}",
            background=lambda: os.unlink(output_path)  # Clean up after sending
        )

    except Exception as e:
        # Clean up if error occurs
        if os.path.exists(output_path):
            os.unlink(output_path)
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)