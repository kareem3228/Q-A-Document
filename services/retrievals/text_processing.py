import re

import asyncio
from sqlalchemy.ext.asyncio import AsyncSession

def clean_text(text:str):
    text= text.replace("\r\n","\n").replace("\r","\n")
    text=re.sub(r"[ \t]+"," ",text)
    text=re.sub(r" *\n *","\n",text)
    text=re.sub(r"\n{3,}","\n\n",text)
    return text.strip()


def chunk_text(text:str,tokenizer,chunk_size:int,overlap:int,file_name:str,page:int):
    chunks=[]
    start=0
    tokens=tokenizer.encode(text, add_special_tokens=False)
    if chunk_size<=0:
            raise ValueError("chunk_size must be positive")
    if chunk_size<=overlap or overlap <0:
           raise ValueError("overlap must be non-negative and smaller than chunk_size")
        
    while start<len(tokens):
        tokens_chunks=tokens[start:start+chunk_size]
        chunks.append({"text":tokenizer.decode(tokens_chunks),
                       "chunk_index":len(chunks),
                       "file_name":file_name,
                       "page":page})
        if start + chunk_size >= len(tokens):
            break
        start+=chunk_size-overlap
    return chunks