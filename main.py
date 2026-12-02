from routers.upload import router as upload_router
from fastapi import FastAPI
from database import asyncsessionlocal
from services.retrievals import bm25
from contextlib import asynccontextmanager
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with asyncsessionlocal() as session:
        bm25.chunks_id, bm25.bm25_index = await bm25.build_bm_25_index(session)

    yield
app=FastAPI()

app.include_router(upload_router)