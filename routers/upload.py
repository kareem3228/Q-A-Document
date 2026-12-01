from fastapi import APIRouter
from services.upload_service import upload_document
from fastapi import UploadFile,File
router=APIRouter()
@router.post("/upload",status_code=201)
async def upload_document_endpoint(file:UploadFile=File(...)):
    text=await upload_document(file=file)
    return {"returned_text":text}