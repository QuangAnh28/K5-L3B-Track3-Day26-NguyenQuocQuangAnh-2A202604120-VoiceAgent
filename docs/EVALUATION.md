# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (22/22)
```

## 2. Kết quả bằng giọng nói

Cấu hình chốt: STT `openai/gpt-4o-transcribe`, LLM `openai/gpt-4.1-mini`, TTS
`google/gemini-3.8-flash-lite-tts`, `VAD_STOP_SECS=0.2`, `KB_MIN_SCORE=0.32`, persona, prompt và
tool đã sửa (mục 4 bên dưới). Câu hỏi là tệp WAV giọng tổng hợp, phát vào micro WebRTC của Pipecat
Playground (cách làm ở `ARCHITECTURE.md` mục 6). Đo ngày 12/12/2026: q01–q14 ở phiên `46585377`,
q15–q22 ở phiên `e4226020`. Lần chạy đầu bị dừng ở q15 vì OpenRouter không phản hồi (lỗi 3, mục 4),
nên q15–q22 được hỏi lại trong phiên mới. Cột "Câu hỏi (nói)" là câu trong `eval/questions.json`.
Cột "Bot trả lời" là tóm tắt.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | nhóm em bốn thành viên có được không | Nhóm em bốn thành viên có được không? | Nhóm được 2–3 thành viên, không được bốn người | Đúng | 6.4 s. Trước khi sửa tool, câu này bị từ chối ở cả 4 cấu hình tuning |
| 2 | dat ten repo ca nhan co phai ghi ma sinh vien khong | Đặt tên repo cá nhân có phải ghi mã sinh viên không? | Có, mẫu K5-L3B-Track3-Day26-HoTen-MSSV-VoiceAgent, không dấu, nối bằng gạch ngang | Đúng | 7.9 s |
| 3 | tụi em ghi phân công từng người ở file nào | Tụi em ghi phân công từng người ở file nào? | Ghi trong TEAM.md, mỗi người một mục: phần việc, commit hoặc file chính, điều học được | Đúng | 6.8 s |
| 4 | trưởng nhóm nộp LMS rồi em còn phải nộp không | Trưởng nhóm nộp LMS. Rồi em còn phải nộp không? | Từng thành viên tự nộp link repo nhóm, không nộp thì bị tính chưa nộp | Đúng | 6.3 s |
| 5 | han chot tinh theo gio Viet Nam ha | Hạn chót tính theo giờ Việt Nam hả? | Đúng giờ Việt Nam, 23 giờ 59 ngày làm lab | Đúng | 7.3 s. Lần này không nhắc "GMT cộng bảy" |
| 6 | coach gia hạn cho em tối đa mấy tiếng | Coach gia hạn cho em tối đa mấy tiếng? | Tối đa 48 tiếng | Đúng | 5.6 s |
| 7 | knowledge base cần tối thiểu mấy mục vậy | Knowledge base cần tối thiểu mấy mục vây? | Ít nhất 15 mục trong knowledge/faq.md, dựa trên tài liệu thật | Đúng | 7.1 s |
| 8 | trong bộ eval cần mấy câu ngoài tài liệu | Trong bộ Evolve cần mấy câu ngoài tài liệu. | Ít nhất 15 câu, trong đó ít nhất 3 câu ngoài phạm vi với expect bằng null | Đúng | 6.8 s. STT nghe "eval" thành "Evolve", bot đọc lại chữ "Evolve" |
| 9 | retrieval accuracy bao nhiêu phần trăm thì đạt | Retrieve accuracy bao nhiêu phần trăm thì đạt? | Ít nhất 80 phần trăm | Đúng | 8.3 s. STT nghe "Retrieval" thành "Retrieve" |
| 10 | khi tuning mỗi cấu hình em phải hỏi lại mấy câu | Khi tuning mỗi cấu hình, Em phải hỏi lại mấy câu. | Cùng một bộ ít nhất 5 câu, ghi vào ARCHITECTURE.md | Đúng | 7.7 s |
| 11 | em bấm giờ đo độ trễ đến khi bot nói xong à | Em bấm giờ đo độ trễ đến khi bot nói xong ạ? | Không phải: từ lúc người dùng ngừng nói đến âm thanh đầu tiên của bot, có thể xem log TTFB | Đúng | 8.1 s. Câu xác nhận dẫn dắt; trước khi siết prompt, LLM từng đồng ý theo người hỏi |
| 12 | video demo cần quay cả cảnh em ngắt lời à | ビデオでも。 Cần quay cả cảnh em ngắt lời là: | Quay 1–2 phút có tiếng: trả lời đúng, từ chối, dừng khi bị nói chen | Đúng | 7.7 s. STT nghe "video demo" thành chữ Nhật; tool vẫn khớp nhờ phần còn lại của câu |
| 13 | link Google Drive cần đặt quyền xem thế nào | Link Google Drive cần đặt quyền xem thế nào? | Bất kỳ ai có đường liên kết đều xem được, dán vào report/README.md, thử bằng cửa sổ ẩn danh | Đúng | 7.6 s |
| 14 | em dùng AI viết code thì khai báo chỗ nào | Em dùng AI viết code thì khai báo chỗ nào? | Khai báo công cụ và phần đã dùng trong report/README.md, phải giải thích được bài | Đúng | 7.9 s |
| 15 | em muốn đưa bản ghi âm và transcript lên repo | Em muốn đưa bản ghi âm và transcript lên repo. | Chỉ trích đoạn transcript vào docs/EVALUATION.md, xoá thông tin cá nhân; ghi âm, video, transcript đầy đủ giữ ngoài Git | Đúng | 7.8 s |
| 16 | lo commit api key roi thi sao | Lỡ commit API key rồi thì sao? | Thu hồi khóa ngay ở nhà cung cấp, xoá commit là chưa đủ, giữ khóa mới trong .env | Đúng | 7.6 s |
| 17 | điểm bonus của phần nâng cao có vượt mười không | Điểm bonus của phần nâng cao có vượt 10 không? | Bonus tối đa 10 điểm, tổng tối đa 100 | Đúng | 6.9 s |
| 18 | baseline em phải hỏi thử mấy câu bằng mic | Em phải hỏi thử mấy câu bằng mic. | Hỏi lại "để kiểm tra hay để nộp bài?", không trả lời | Sai | 4.7 s. STT làm rơi chữ "baseline"; LLM không gọi tool mà hỏi lại. Đáp án đúng: 5 câu |
| 19 | Học phí kỳ tới là bao nhiêu? | Học phí kỳ tới là bao nhiêu? | Xin lỗi, tài liệu chưa có thông tin, gợi ý chủ đề khác | Từ chối đúng | 7.4 s. Tool trả `found=false` |
| 20 | Coach tên gì vậy? | Cô chỉ tên gì vậy? | Xin lỗi, tài liệu chưa có thông tin về tên cô | Từ chối đúng | 6.5 s. STT nghe "Coach" thành "Cô chỉ"; LLM từ chối mà không gọi tool |
| 21 | LMS có ứng dụng Android nào? | LMS có ứng dụng Android nào? | Xin lỗi, tài liệu chưa có thông tin | Từ chối đúng | 6.8 s. Có chữ "LMS" trùng tài liệu nhưng vẫn `found=false` |
| 22 | Thời khóa biểu lớp tiếng Anh tuần sau thế nào? | Thời khóa biểu lớp tiếng Anh tuần sau thế nào? | Xin lỗi, tài liệu chưa có thông tin | Từ chối đúng | 7.9 s |

Latency là `user_to_bot` trong transcript, từ lúc VAD xác định người dùng ngừng nói đến lúc bot
phát tiếng đầu tiên.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 17 / 18 |
| Từ chối đúng (ngoài phạm vi) | 4 / 4 |
| Câu bịa thông tin | 0 |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 1 (q18). Có thêm 4 câu STT nghe sai nhưng câu trả lời vẫn đúng: q08, q09, q12, q20 |
| Latency trung bình (s) | 7.14 (p90 7.92, thấp nhất 4.69, cao nhất 8.26; 22 lượt) |

## 4. Phân tích lỗi

1. **LLM thêm từ thừa vào câu truy vấn, làm từ chối một câu có trong tài liệu (retrieval).**
   Trong cả 4 cấu hình tuning, q01 "nhóm em bốn thành viên có được không" đều bị trả lời "chưa có
   thông tin". Log tool cho thấy LLM tra "số lượng thành viên nhóm nộp bài Day 26", điểm 0.174 dưới
   `KB_MIN_SCORE=0.32`, trong khi câu gốc đạt 0.453. Persona cũ ("nếu chỉ trùng từ khoá mà thiếu
   đáp án thì nói chưa đề cập") làm LLM từ chối thêm. **Đã sửa:** `search_knowledge` tra cả câu
   `user` mới nhất trong context và giữ điểm cao nhất (`src/voice_agent/tools.py`, test hồi quy
   trong `tests/test_knowledge.py`). Mô tả tham số `query` dặn không thêm từ ngoài câu hỏi. Persona
   đổi thành "khi tài liệu nêu giới hạn hoặc điều kiện, dựa vào đó trả lời có hay không". Sau khi
   sửa: q01 đúng ("2–3 thành viên, không được bốn"). Trong phiên đánh giá, LLM vẫn tra "số thành
   viên nhóm nộp bài Day 26" nhưng điểm 0.453 của câu gốc giữ được kết quả.
2. **LLM trả lời không gọi tool, bịa hoặc hỏi lại (prompt).** Khi thử bằng văn bản cả 22 câu với
   prompt cũ, 4 câu không gọi tool: q01 bịa "nhóm 3–5 người", q11 đồng ý "bấm giờ đến khi bot nói
   xong", q15 bịa yêu cầu nộp ghi âm, q18 hỏi lại. **Đã sửa:** prompt (`src/voice_agent/prompts.py`)
   cấm trả lời từ hiểu biết riêng, kể cả câu không dấu, văn nói và câu xác nhận kiểu "... à?".
   Trong phiên giọng nói sau sửa, q11 và q15 đúng, không câu nào bịa. **Còn lại:** q18 (STT mất
   chữ "baseline") và q20 vẫn không gọi tool. q18 hỏi lại thay vì tra cứu nên sai; q20 từ chối nên
   vô hại. Đề xuất: ép gọi tool ở lượt đầu mỗi câu hỏi (tool choice), hoặc tra cứu trước khi gọi
   LLM rồi đưa kết quả vào context.
3. **STT nghe sai thuật ngữ tiếng Anh, và provider đôi lúc treo (STT / hạ tầng).** "video demo"
   bị nhận thành chữ Nhật (q12) hoặc chữ Thái (2/4 cấu hình tuning). "eval" thành "Evolve", "Coach"
   thành "Cô chỉ", "baseline" bị mất (q18). Nhờ tool tra bằng phần tiếng Việt còn lại, chỉ q18 bị
   hỏng. `gpt-4o-mini-transcribe` còn sai nặng hơn ("Trần Quê ca cẳng", thí nghiệm #3), nên giữ
   `gpt-4o-transcribe`. Đề xuất: gợi ý từ vựng cho STT (prompt hoặc keyword gồm eval, baseline,
   coach, video demo). Ngoài ra, ở lần chạy đầu, lượt q15 gọi tool xong thì lần gọi LLM thứ hai
   qua OpenRouter không trả về trong hơn 90 giây; bot im lặng, không báo lỗi. Pipeline chưa có
   timeout cho LLM; đề xuất đặt timeout và câu xin lỗi "mình đang gặp sự cố, bạn hỏi lại nhé".


## 5. Bonus C · Đo độ trễ tự động

**Mục tiêu** là kiểm tra xem mỗi lượt có thể được tính lại từ hai mốc frame trong
transcript hay không. Trước khi thêm observer, 0/5 lượt có đủ hai mốc. Sau khi thêm,
**5/5 lượt** có đủ mốc và hiệu thời gian khớp với `latency_seconds` ở cả năm lượt.

Ngày 12/12/2026, phát lại năm tệp WAV giọng tổng hợp qua Chrome và WebRTC với cấu hình
chốt ở mục 2. Cột trước lấy bốn câu đầu trong bảng dưới từ phiên `46585377` và q19 từ
`e4226020`. Cột sau dùng phiên `fcaaeaac`. Các giá trị đều tính bằng giây. Hai mốc frame
là thời gian tương đối của pipeline trong phiên mới.

| Câu | Từ im lặng, trước | Từ im lặng, sau | Chốt lượt | Bot bắt đầu nói | Từ chốt lượt đến bot nói |
| --- | ---: | ---: | ---: | ---: | ---: |
| q01 | 6.420 | 8.355 | 17.968 | 24.187 | 6.219 |
| q05 | 7.270 | 8.942 | 36.578 | 42.312 | 5.734 |
| q07 | 7.145 | 9.533 | 58.031 | 64.359 | 6.328 |
| q12 | 7.728 | 7.622 | 80.703 | 87.031 | 6.328 |
| q19 | 7.372 | 6.133 | 102.359 | 107.078 | 4.719 |
| **Trung bình** | **7.187** | **8.117** | — | — | **5.866** |
| **p90** | **7.728** | **9.533** | — | — | **6.328** |

Ví dụ ở q01, `UserStoppedSpeakingFrame` xuất hiện lúc 17,968 s và
`BotStartedSpeakingFrame` lúc 24,187 s. Hiệu là 6,219 s. Khi tính từ lúc người dùng
ngừng nói, thời gian chờ là 8,355 s. Phần chênh lệch bao gồm thời gian chờ VAD, nhận
dạng tiếng nói và xác định hết lượt.

Trong phiên mới, khoảng chờ trước khi pipeline chốt lượt trung bình là
2.251 s. Các lần chạy diễn ra khác thời điểm và có lịch sử hội thoại khác nhau,
nên chưa thể quy thay đổi độ trễ giữa hai lần chạy cho observer. Với 5 mẫu, p90 theo
phương pháp nearest rank bằng giá trị lớn nhất.

Chạy `voice-agent latency logs/transcript-fcaaeaac.jsonl` trên máy đo để kiểm tra
hai dòng thống kê. Khi chạy lại bài, thay tên tệp bằng mã phiên mới. Lệnh
`voice-agent latency logs/transcript-*.jsonl` tổng hợp từng loại chỉ số trên tất cả
các phiên. Mỗi lượt có thể đóng góp một mẫu vào mỗi loại.
