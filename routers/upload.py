from fastapi import APIRouter
from services.upload_service import upload_document
from fastapi import UploadFile,File
from sqlalchemy.ext.asyncio import AsyncSession
router=APIRouter()
from database import get_db
from fastapi import Depends
@router.post("/upload",status_code=201)
async def upload_document_endpoint(file:UploadFile=File(...),session:AsyncSession=Depends(get_db)):
    text=await upload_document(file=file,session=session)
    return {"returned_text":text}