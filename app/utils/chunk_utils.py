from typing import List

def simple_chunk(text: str, max_chars: int = 1200, overlap: int = 150) -> List[str]:
    chunks = []
    start = 0
    
    while start < len(text):
        end = min(start + max_chars, len(text))
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap if end - overlap > start else end

    return [c.strip() for c in chunks if c.strip()]