from services.retrievals.embeding import embed_text
from services.retrievals.text_processing import clean_text,chunk_text
async def process_one_doc(doc,tokenizer,chunk_size:int,overlap:int,file_name:str,page:int):
     if not doc:
          raise ValueError(f"document has no content")
     clean_docs=clean_text(doc)
     if not clean_docs:
               raise ValueError(f"document contains no content after cleaning")
     chunks=chunk_text(text=clean_docs,tokenizer=tokenizer,chunk_size=chunk_size,overlap=overlap,file_name=file_name,page=page)
     for chunk in chunks:
               chunk["embedding"]=embed_text(chunk["text"])
     return chunks
