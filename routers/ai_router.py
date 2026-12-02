from fastapi import APIRouter
from services.ai_service import get_assistance_gemini
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from fastapi.responses import StreamingResponse
from schemas.ai_schema import Airesponse
router=APIRouter()

@router.post("/doc_assistant/ai/gemini",status_code=200)
async def get_assistance_endpoint(query:Airesponse,session:AsyncSession=Depends(get_db)):
    return StreamingResponse(get_assistance_gemini(user_preference=query.query,session=session),media_type="text/plain")

