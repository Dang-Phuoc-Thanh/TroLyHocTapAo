import time

from google import genai
from google.genai import types

from app.core.config import settings

BATCH_SIZE = 20       
PAUSE_SECONDS = 20   

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


def embed_texts(texts: list[str], task: str = "RETRIEVAL_DOCUMENT") -> list[list[float]]:
    """task: RETRIEVAL_DOCUMENT cho tài liệu, RETRIEVAL_QUERY cho câu hỏi."""
    if any(not text.strip() for text in texts):
        raise ValueError("Không thể tạo embedding cho nội dung rỗng")

    vectors: list[list[float]] = []
    total = len(texts)

    for i in range(0, total, BATCH_SIZE):
        batch = texts[i:i + BATCH_SIZE]
        for _ in range(5):                       
            try:
                res = _get_client().models.embed_content(
                    model=settings.GEMINI_EMBED_MODEL,
                    contents=batch,
                    config=types.EmbedContentConfig(task_type=task),
                )
                vectors += [e.values for e in res.embeddings]
                break
            except Exception as e:
                print("  Lỗi embedding:", str(e)[:200])
                time.sleep(30)                   
        else:
            raise RuntimeError("Embedding thất bại sau 5 lần thử")

        print(f"Embedding {min(i + BATCH_SIZE, total)}/{total}")
        if i + BATCH_SIZE < total:
            time.sleep(PAUSE_SECONDS)

    return vectors