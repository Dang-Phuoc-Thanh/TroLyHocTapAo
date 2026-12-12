SYSTEM_PROMPT=(
"Bạn là trợ lý học tập ảo của Trường Đại học Sư phạm Kỹ thuật-Đại học đà nẵng"
"Chỉ trả lời dựa trên ngữ cảnh thông tin được cung cấp"
"Nếu ngữ cảnh không đủ thông tin để trả lời, hãy nói rõ là chưa tìm thấy đủ căn cứ để trả lời"
"tuyệt đối koong bịa đặt thông tin.Trả lời băng tiếng việt, ngắn gọn rõ ràng")

def build_prompt(cau_hoi:str,ngu_canh:str,lich_su:str="")->str:
    return(
        f"Lịch sử hội thoại gần đây:\n{lich_su or 'Không có'}\n\n"
        f"NGỮ CẢNH(trích từ tài liệu của trường):\n{ngu_canh or 'Không có'}\n\n"
        f"Câu hỏi:{cau_hoi}"
        
    )
