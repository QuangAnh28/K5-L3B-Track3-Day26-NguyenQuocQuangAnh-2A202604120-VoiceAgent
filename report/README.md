# Báo cáo lab Day 26 · Trợ lý nộp bài

| Người nộp | Mã sinh viên | Lớp | Hình thức |
| --- | --- | --- | --- |
| Nguyễn Quốc Quang Anh | 2A202604120 | L3B | Cá nhân |

Agent giúp học viên tra cứu hướng dẫn nộp lab Day 26 bằng tiếng Việt. Bộ tài liệu có 18 mục về làm nhóm, đặt tên repo, đánh giá, hạn nộp, quyền xem video và khai báo AI. [Nguồn kiến thức](../knowledge/faq.md) · [Kiến trúc và tuning](../ARCHITECTURE.md) · [Đánh giá](../docs/EVALUATION.md).

## Video demo

[Xem video demo trên Google Drive · 93 giây](https://drive.google.com/file/d/1XiZQbXvaX8NvbVL5vTG2AvIMxHralNVg/view?usp=sharing)

Phiên demo dùng giao diện Pipecat Playground. Câu hỏi tiếng Việt được phát từ tệp âm thanh tổng hợp vào kênh micro WebRTC. Bot nhận dạng câu hỏi, gọi công cụ tra cứu và trả lời thành tiếng ngay trong phiên. Video có đủ ba tình huống:

1. Câu trong tài liệu: "Hạn chót tính theo giờ Việt Nam hả?" Bot trả lời 23 giờ 59 ngày làm lab, GMT cộng bảy.
2. Câu ngoài tài liệu: "Học phí kỳ tới là bao nhiêu?" Bot từ chối và gợi ý chủ đề khác.
3. Ngắt lời: khi bot đang trả lời câu về knowledge base, câu "Coach gia hạn cho em tối đa mấy tiếng?" chen vào. Bot dừng ngay (sự kiện `botInterrupted` hiện trên Playground) rồi trả lời gia hạn tối đa 48 giờ.

Phiên demo: `f8f7c597`.

## Khai báo sử dụng AI

| Công cụ | Phần sử dụng |
| --- | --- |
| Codex | Đọc đề và rubric, biên soạn FAQ và bộ câu hỏi, tích hợp OpenRouter, viết kiểm thử và tự động hóa các phiên Chrome qua WebRTC. Triển khai bonus C, ghi hai mốc frame và đối chiếu số đo trước và sau trên 5 câu hỏi. |
| Gemini TTS qua OpenRouter | Tạo âm thanh đầu vào cho các câu hỏi cố định và phát câu trả lời của agent. Hai bên dùng hai giọng riêng. |
| GPT-4o Transcribe và GPT-4.1 Mini qua OpenRouter | Nhận dạng âm thanh và tạo câu trả lời trong pipeline của lab. |
| Claude Code (Claude Opus 5.5) | Sửa test adapter TTS. Kiểm tra thí nghiệm tuning CP4. Tìm và sửa lỗi grounding: tool tra cứu thêm câu gốc của người dùng, siết prompt, đổi persona. Sửa lỗi `KeyError` của `voice-agent check`, thêm test hồi quy. Kiểm tra đánh giá 22 câu bằng giọng nói, viết `ARCHITECTURE.md` và `docs/EVALUATION.md` từ log thật. |

Kết quả nhận dạng, câu trả lời và độ trễ được lấy từ các phiên chạy thực tế. Cùng một đoạn âm thanh được phát lại để so sánh cấu hình.
