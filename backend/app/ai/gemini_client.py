import time

from google import genai
from google.genai import types

from app.core.config import settings
from app.rag.prompt import SYSTEM_PROMPT

_client = None

# Model chính lấy từ .env, model dự phòng dùng khi model chính cứ lỗi
MODELS = list(dict.fromkeys([settings.GEMINI_CHAT_MODEL, "gemini-2.5-flash-lite"]))
DO_TRE = [2, 5, 10]        # chờ 2s, 5s, 10s giữa các lần thử


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


def _la_loi_tam_thoi(e: Exception) -> bool:
    """Chỉ quá tải (503) hoặc hết hạn mức tạm thời (429) mới đáng thử lại."""
    s = str(e)
    return any(k in s for k in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED"))


def generate(prompt: str, system: str = SYSTEM_PROMPT) -> str:
    loi_cuoi = None
    for model in MODELS:
        for lan, cho in enumerate(DO_TRE, start=1):
            try:
                res = _get_client().models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system,
                        temperature=0.2,
                    ),
                )
                if res.text:
                    return res.text
                loi_cuoi = RuntimeError("Gemini trả về rỗng")
            except Exception as e:
                loi_cuoi = e
                if not _la_loi_tam_thoi(e):
                    raise                       # sai key, sai tên model... thì báo ngay
                print(f"[GEMINI] {model} lần {lan} lỗi tạm thời: {str(e)[:120]}")
            time.sleep(cho)
        print(f"[GEMINI] {model} vẫn lỗi, chuyển sang model dự phòng")
    raise RuntimeError(f"Gemini không phản hồi: {loi_cuoi}")