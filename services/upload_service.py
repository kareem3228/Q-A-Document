from fastapi import UploadFile
from pypdf import PdfReader
from io import BytesIO
from services.retrievals.ingestion import process_one_doc
from services.retrievals.embeding import model
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.chunks import Chunks
from services.retrievals.bm25 import build_bm_25_index
from services.retrievals import bm25
from fastapi import HTTPException
from sqlalchemy import delete
async def upload_document(file:UploadFile,session:AsyncSession):
    contents = await file.read()

    pdf = PdfReader(BytesIO(contents))
    file_name=file.filename
    await session.execute(delete(Chunks).where(Chunks.file_name==file_name))
    text = ""
    try:
        for page_number,page in enumerate(pdf.pages,start=1):
            text = page.extract_text() or ""
            chunks=await process_one_doc(tokenizer=model.tokenizer,doc=text,chunk_size=100,overlap=20,file_name=file_name,page=page_number)
            for chunk in chunks:
                chunk=Chunks(file_name=chunk["file_name"],chunk_index=chunk["chunk_index"],text=chunk["text"],embedding=chunk["embedding"],page=chunk["page"])
                session.add(chunk)
            await session.commit()
            bm25.chunks_id,bm25.bm25_index =await build_bm_25_index(session=session)

    except ValueError as e:
        await session.rollback()
        raise HTTPException(status_code=400,detail=str(e))from e
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=400,detail=str(e))from e
    return text