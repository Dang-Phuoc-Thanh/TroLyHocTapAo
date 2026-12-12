import re
from app.core.config import settings

_DIEU= re.compile(r"(?m)^(?=Điều\s+\d+[\.:])")

def _split_size(text:str, size:int ,overlap:int)->list[str]:
    if len(text)<=size:
        return[text]
    out,start=[],0
    while start<len(text):
        out.append(text[start:start+size])
        start+=size-overlap
    return out

def chunk_text(text:str)->list[str]:
    if not text.strip():
        return []
    section= [s.strip() for s in _DIEU.split(text) if  s.strip()] or [text]
    chunks :list[str]=[]
    for sec in section:
        chunks+= _split_size(sec,settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
    return chunks
