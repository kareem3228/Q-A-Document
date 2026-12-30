from services.retrievals.vector_retrieval import find_similar_chunks
from services.retrievals.vector_retrieval import find_similar_chunks
from services.retrievals.context_builder import build_context
from services.retrievals.bm25 import build_bm_25_index,search_bm25
from services.retrievals.rank_fusion import reciprocal_rank_fusion
from models.chunks import Chunks
from sqlalchemy import select
from services.retrievals import bm25
from sqlalchemy.ext.asyncio import AsyncSession
from sentence_transformers import CrossEncoder
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
async def retrieve_data(query:str,session:AsyncSession):
        chunks=await find_similar_chunks(k=10,session=session,query=query)
        vector_chunks_id=[]
        for chunk in chunks:
            vector_chunks_id.append(chunk.id)
        bm_chunks_id=search_bm25(index=bm25.bm25_index,query=query,chunks_id=bm25.chunks_id,top_k=10)
        fused_chunks_id=reciprocal_rank_fusion(bm_chunk_id_ranking=bm_chunks_id,vector_chunk_id_ranking=vector_chunks_id)
        result=await session.execute(select(Chunks).where(Chunks.id.in_(fused_chunks_id)))
        chunks=result.scalars().all()
        chunks_by_id = {chunk.id: chunk for chunk in chunks}

        chunks = [
            chunks_by_id[chunk_id]
            for chunk_id in fused_chunks_id
            if chunk_id in chunks_by_id
        ]
        pairs=[[query,chunk.text] for chunk in chunks]
        scores=reranker.predict(pairs)
        ranked=sorted(zip(scores,chunks),key=lambda x: x[0],reverse=True)
        chunks=[chunk for score,chunk in ranked[:4]]
        context_chunks= build_context(chunks=chunks)
        return context_chunks