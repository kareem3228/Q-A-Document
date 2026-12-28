from models.chunks import Chunks
def build_context(chunks:list[Chunks]):
    context_chunks=[]
    for chunk in chunks:
        formatted_chunk=f"""
        [source]
        chunk_id: {chunk.id}
        file_name: {chunk.file_name}
        chunk_index: {chunk.chunk_index}
        page: {chunk.page}
        [content]
        text: {chunk.text}
        """
        context_chunks.append(formatted_chunk)
    return context_chunks

