def reciprocal_rank_fusion(bm_chunk_id_ranking:list[int],vector_chunk_id_ranking:list[int]):
    ranking={}
    for chunk_id in vector_chunk_id_ranking:
        ranking[chunk_id]=0
    for chunk_id in bm_chunk_id_ranking:
        ranking[chunk_id]=0

    for rank,chunk_id in enumerate(vector_chunk_id_ranking,start=1):
        ranking[chunk_id]+=1/(60+rank)
    for rank,chunk_id in enumerate(bm_chunk_id_ranking,start=1):
        ranking[chunk_id]+=1/(60+rank)

    ranked_result=sorted(ranking.items(),key=lambda x:x[1],reverse=True)
    return [chunk_id for chunk_id,value in ranked_result]
