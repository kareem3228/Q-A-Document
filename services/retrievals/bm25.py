bm25_index=None
chunks_id=[]
from models.chunks import Chunks
from sqlalchemy import select
from rank_bm25 import BM25Okapi
from sqlalchemy.ext.asyncio import AsyncSession
async def build_bm_25_index(session:AsyncSession):
    result= await session.execute(select(Chunks))
    chunks=result.scalars().all()
    if not chunks:
        return [],None
    tokenized_chunks=[
        chunk.text.lower().split() for chunk in chunks
        ]
    chunks_id=[chunk.id for chunk in chunks]
    bm25_index=BM25Okapi(tokenized_chunks)
    return chunks_id,bm25_index
def search_bm25(index:BM25Okapi,query:str,chunks_id:list[int],top_k:int):
    if index is None:
        raise ValueError("there are no docs found to retrieve data")

    tokenized_query=query.lower().split()
    scores= index.get_scores(tokenized_query)
    ranked_result=sorted(enumerate(scores),key=lambda x:x[1],reverse=True)
    ranked_result=ranked_result[:top_k]
    return [chunks_id[index] for index,scores in ranked_result]