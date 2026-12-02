from sqlalchemy.ext.asyncio import AsyncSession
from services.retrievals.embeding import embed_text
from models.chunks import Chunks
from sqlalchemy import select
async def find_similar_chunks(k:int,session:AsyncSession,query:str):
    embedded_query=embed_text(query)
    distance=Chunks.embedding.cosine_distance(embedded_query)
    impression=select(Chunks,distance.label("distance")).order_by(distance.asc()).limit(k)
    result=await session.execute(impression)
    chunks=result.scalars().all()
    return chunks
