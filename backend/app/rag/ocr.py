import io
import logging
import time
from pathlib import Path

from google import genai
from google.genai import types
from pypdf import PdfReader, PdfWriter

from app.core.config import settings

logger = logging.getLogger(__name__)

PAGES_PER_BATCH=4
OCR_PAGE_ATTEMPTS = 3
PROMPT = (
     "Đây là các trang của một văn bản tiếng Việt được scan. "
    "Hãy chép lại CHÍNH XÁC toàn bộ chữ trong các trang này, giữ nguyên thứ tự, "
    "tiêu đề và số liệu. Bảng biểu chuyển thành các dòng, mỗi hàng một dòng, "
    "các ô cách nhau bằng dấu ' | '. Bỏ qua trang trống. "
    "Chỉ trả về nội dung văn bản, không thêm lời bình."

)
_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


def ocr_pdf(path:str)->str:
    cache=Path(path+" .ocr.txt")
    if cache.is_file() and cache.stat().st_size > 0:
        cached_text = cache.read_text(encoding="utf-8")
        if cached_text.strip():
            return cached_text

    client=_get_client()
    reader= PdfReader(path)
    total = len(reader.pages)
    parts: list[str]=[]

    for start in range(0,total, PAGES_PER_BATCH):
        writer=PdfWriter()
        for i in range(start,min(start +PAGES_PER_BATCH, total)):
            writer.add_page(reader.pages[i])
        buf =io.BytesIO()
        writer.write(buf)

        print(f"OCR trang {start + 1}-{min(start + PAGES_PER_BATCH, total)} / {total} ...")
        batch_text = None
        last_error = None
        for attempt in range(3):
            try:
                res=client.models.generate_content(
                    model=settings.GEMINI_CHAT_MODEL,
                    contents=[
                        types.Part.from_bytes(data=buf.getvalue(), mime_type="application/pdf"),
                        PROMPT
                    ],
                )
                batch_text = (res.text or "").strip()
                if not batch_text:
                    raise RuntimeError("Gemini trả về nội dung OCR rỗng")
                break
            except Exception as e:
                last_error = e
                logger.exception(
                    "OCR request failed: pages=%s-%s attempt=%s/3 model=%s",
                    start + 1,
                    min(start + PAGES_PER_BATCH, total),
                    attempt + 1,
                    settings.GEMINI_CHAT_MODEL,
                )
                if attempt < 2:
                    time.sleep(2)

        if not batch_text:
            message = (
                f"OCR thất bại cho trang {start + 1}-"
                f"{min(start + PAGES_PER_BATCH, total)} sau 3 lần thử"
            )
            if last_error is not None:
                message += f". Lỗi cuối: {type(last_error).__name__}: {last_error}"
                raise RuntimeError(message) from last_error
            raise RuntimeError(message)
        parts.append(batch_text)

    text="\n\n".join(parts)
    cache.write_text(text,encoding="utf-8")
    return text


def ocr_pdf_page(path: str, page_number: int) -> str:
    cache = Path(f"{path}.ocr-page-{page_number}.txt")
    if cache.is_file():
        return cache.read_text(encoding="utf-8").strip()

    reader = PdfReader(path)
    if not 1 <= page_number <= len(reader.pages):
        raise ValueError(f"Không có trang {page_number} trong tài liệu")

    writer = PdfWriter()
    writer.add_page(reader.pages[page_number - 1])
    buffer = io.BytesIO()
    writer.write(buffer)
    client = _get_client()
    last_error = None

    for attempt in range(OCR_PAGE_ATTEMPTS):
        try:
            response = client.models.generate_content(
                model=settings.GEMINI_CHAT_MODEL,
                contents=[
                    types.Part.from_bytes(data=buffer.getvalue(), mime_type="application/pdf"),
                    PROMPT,
                ],
            )
            text = (response.text or "").strip()
            cache.write_text(text, encoding="utf-8")
            return text
        except Exception as error:
            last_error = error
            logger.exception(
                "OCR request failed: page=%s attempt=%s/%s model=%s",
                page_number,
                attempt + 1,
                OCR_PAGE_ATTEMPTS,
                settings.GEMINI_CHAT_MODEL,
            )
            if attempt + 1 < OCR_PAGE_ATTEMPTS:
                time.sleep(2)

    message = f"OCR thất bại cho trang {page_number} sau {OCR_PAGE_ATTEMPTS} lần thử"
    if last_error is not None:
        message += f". Lỗi cuối: {type(last_error).__name__}: {last_error}"
        raise RuntimeError(message) from last_error
    raise RuntimeError(message)