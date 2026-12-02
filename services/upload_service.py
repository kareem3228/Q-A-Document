from fastapi import UploadFile
from pypdf import PdfReader
from io import BytesIO
async def upload_document(file:UploadFile):
    contents = await file.read()

    pdf = PdfReader(BytesIO(contents))

    text = ""
    for page in pdf.pages:
        text += page.extract_text() or ""

    return text