# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC (SmallWebRTC) ─► Silero VAD + smart-turn ─► STT ─► LLM ◄──► search_knowledge
                                                                 │          (knowledge/faq.md)
Loa ◄── WebRTC ◄──────────────────────────────────────── TTS ◄───┘
        user / assistant / metric ──► logs/transcript-<session>.jsonl
```

Pipeline nằm trong `src/voice_agent/bot.py`: `transport.input() → stt → user_aggregator → llm →
tts → transport.output() → assistant_aggregator`. Cả STT, LLM và TTS đều gọi qua OpenRouter
(`https://openrouter.ai/api/v1`) bằng một `OPENROUTER_API_KEY`. TTS dùng adapter riêng
`src/voice_agent/openrouter_tts.py`, đọc PCM theo luồng và lấy sample rate từ header
`audio/pcm;rate=...`. Transcript ghi ở các sự kiện `on_user_turn_stopped`,
`on_assistant_turn_stopped`, và hai observer ghi độ trễ vào các dòng `metric` (mục 7).

**Domain:** trợ lý nộp bài lab Day 26 (Voice Agent), nói tiếng Việt.
**Người dùng mục tiêu:** học viên K5 chuẩn bị nộp bài lab.
**Phạm vi trả lời:** 18 mục trong `knowledge/faq.md`, tóm từ `SUBMISSION.md`, `RULES.md`,
`RUBRIC.md`, `CHECKPOINTS.md`: làm nhóm, đặt tên repo, nộp LMS, hạn chót và gia hạn,
knowledge base, bộ eval, retrieval, tuning, đo độ trễ, video demo, quyền xem Drive, khai báo AI,
transcript và ghi âm, lộ API key, bonus, baseline. Mọi câu khác (học phí, tên coach, ứng dụng
LMS, thời khoá biểu…) phải từ chối.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenRouter · `openai/gpt-4o-transcribe` | `language=vi` | Nhận đúng câu tiếng Việt văn nói. Bản `gpt-4o-mini-transcribe` nhanh hơn 0.5 s nhưng nghe sai q12 (thí nghiệm #3, mục 4) |
| LLM | OpenRouter · `openai/gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Gọi tool ổn định, TTFB khoảng 1 s. Temperature thấp để bám tài liệu |
| TTS | OpenRouter · `google/gemini-3.8-flash-lite-tts` | `TTS_VOICE=Zephyr`, `TTS_SPEED=1.0`, `TTS_INSTRUCTIONS` đọc tiếng Việt, giọng ấm | TTFB 2.71 s so với 5.35 s của `gemini-2.5-flash-tts`, cùng giọng và PCM 24 kHz (thí nghiệm #2) |
| VAD / turn-taking | Silero VAD + smart-turn (`TurnAnalyzerUserTurnStopStrategy`) | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | 0.2 không cắt lời lần nào trong thí nghiệm. 0.6 chỉ cộng thêm độ trễ (thí nghiệm #1). Bật ngắt lời để đáp ứng demo barge-in |
| Knowledge base | 18 mục, nguồn: tài liệu đề bài trong repo | `KB_TOP_K=3`, `KB_MIN_SCORE=0.32` | Ngưỡng 0.32 cho retrieval 22/22 câu eval, gồm 4 câu ngoài phạm vi trả `found=false` (`voice-agent eval`) |

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc: trả lời tiếng Việt, tối đa 3 câu
  ngắn, không markdown hay emoji vì câu trả lời được đọc thành tiếng. Mọi câu hỏi kiến thức PHẢI
  gọi `search_knowledge` trước và chỉ dùng kết quả tool. Không trả lời từ hiểu biết riêng, kể cả
  câu không dấu, văn nói hay câu hỏi xác nhận kiểu "... à?". Câu chào và cảm ơn thì không gọi tool.
- **`found=false`:** prompt buộc nói đúng câu "Xin lỗi, mình chưa có thông tin này trong tài
  liệu." rồi gợi ý chủ đề khác. Khi `found=false`, tool trả `results: []`, nên LLM không có dữ liệu
  để bịa.
- **Tool tra cứu cả câu người dùng nói** (`src/voice_agent/tools.py`): handler tìm bằng `query` do
  LLM viết lại, và bằng câu `user` mới nhất trong context (lời STT), rồi giữ điểm cao nhất của từng
  mục. Lý do: ở phiên đo, LLM viết lại q01 thành "số lượng thành viên nhóm nộp bài Day 26", điểm
  0.174 dưới ngưỡng 0.32, nên bot từ chối một câu có trong tài liệu. Mô tả tham số `query` cũng
  dặn không thêm từ ngoài câu hỏi. Có test hồi quy trong `tests/test_knowledge.py`.
- **Persona** chỉ chứa giọng điệu và cách đọc con số, không chứa kiến thức. Persona cũ có câu
  "nếu chỉ trùng từ khoá mà thiếu đáp án thì nói chưa đề cập", làm LLM từ chối cả câu suy ra được
  ("nhóm 4 người" so với "2–3 người"), nên đã thay bằng "khi tài liệu nêu giới hạn hoặc điều kiện,
  dựa vào đó trả lời có hay không".
- **Ngưỡng `KB_MIN_SCORE=0.32`:** cao hơn mặc định 0.2 để câu ngoài phạm vi có từ trùng (ví dụ
  "LMS có ứng dụng Android" trùng chữ LMS, 0.155) vẫn `found=false`.
- **Log:** `logs/transcript-*.jsonl` chỉ ghi văn bản lời người dùng, lời bot và độ trễ; không ghi
  audio, không ghi API key (`TranscriptLogger`). `voice-agent check` che key (`sk-o…test`).
  Thư mục `logs/` nằm trong `.gitignore`. `docs/EVALUATION.md` chỉ trích đoạn transcript.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

**Cách đo.** Mỗi cấu hình chạy một server riêng, hỏi cùng 5 câu theo cùng thứ tự: q01 (nhóm 4 người),
q05 (múi giờ hạn chót), q07 (số mục knowledge base), q12 (video demo cần quay gì), q19 (học phí,
ngoài phạm vi). Câu hỏi là 5 tệp WAV cố định, phát vào kênh micro WebRTC của Pipecat Playground
trong Chrome headless, nên cả 4 cấu hình nghe đúng cùng một âm thanh. Câu sau chỉ được phát khi
bot đã nói xong câu trước. Latency là `user_to_bot` do `UserBotLatencyObserver` ghi vào
transcript, tính từ lúc VAD xác định người dùng ngừng nói đến lúc bot bắt đầu phát tiếng.
Số trung bình lấy bằng `voice-agent latency logs/transcript-<session>.jsonl`. TTFB từng thành
phần đọc trong log server, có tính cả câu chào. Đo ngày 12/12/2026.

**Về baseline.** `.env.example` gốc của đề dùng OpenAI (`gpt-realtime-2.1-mini`, giọng `marin`)
và cần `OPENAI_API_KEY`. Bài này chỉ có key OpenRouter, nên baseline #0 là `.env.example` sau khi
chuyển cả ba service sang OpenRouter, với các tham số còn lại giữ như mẫu (VAD 0.2, temperature
0.3, max tokens 300, top-k 3). Ở thời điểm đo, persona và prompt là bản cũ. Hai thứ này được sửa
sau thí nghiệm, xem mục 3 và `docs/EVALUATION.md`.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`): STT `openai/gpt-4o-transcribe`, LLM `openai/gpt-4.1-mini`, TTS `google/gemini-2.5-flash-tts`, `VAD_STOP_SECS=0.2` | 9.97 (p90 11.51) | 0 | 4 / 5 | TTFB TB: TTS 5.35 s, STT 1.33 s, LLM 1.07 s. TTS là nút cổ chai. Sai q01. Phiên `dbd7c44c` |
| 1 | `VAD_STOP_SECS=0.6` | 10.60 (p90 13.98) | 0 | 4 / 5 | Chậm hơn baseline 0.6 s, đúng bằng phần chờ im lặng tăng thêm. Không giảm số lần bị cắt lời vì baseline vốn đã 0. Sai q01. Phiên `d866ab08` |
| 2 | `TTS_MODEL=google/gemini-3.8-flash-lite-tts` | **7.65** (p90 8.98) | 0 | 4 / 5 | TTFB của TTS giảm từ 5.35 s xuống 2.71 s. Giọng và định dạng PCM 24 kHz không đổi, câu trả lời vẫn đúng như baseline. Sai q01. Phiên `4705cc7d` |
| 3 | Như #2, thêm `STT_MODEL=openai/gpt-4o-mini-transcribe` | 7.04 (p90 9.15) | 0 | 3 / 5 | Nhanh nhất nhưng STT nghe q12 thành "Video demo Trần Quê ca cẳng…", nên bot từ chối một câu có trong tài liệu. Sai q01, q12. Phiên `34a528af` |

"Đúng" nghĩa là câu trả lời khớp `knowledge/faq.md`, hoặc từ chối đúng với q19. "Bị cắt lời" là số
lần bot coi người dùng đã nói xong khi câu hỏi chưa hết, tức một câu bị tách thành nhiều lượt
`user`. Cả 4 cấu hình đều bằng 0.

Kết luận cấu hình chốt và trade-off: chọn **cấu hình #2**, tức baseline đổi TTS sang
`google/gemini-3.8-flash-lite-tts` và giữ STT `openai/gpt-4o-transcribe`, `VAD_STOP_SECS=0.2`.

- **Vì sao đổi TTS:** TTS chiếm khoảng một nửa độ trễ ở baseline. Đổi model TTS giảm latency trung
  bình 2.3 s (từ 9.97 s xuống 7.65 s) mà không mất câu đúng nào.
- **Vì sao bỏ #3 dù nhanh hơn 0.6 s:** STT mini làm hỏng một câu trong phạm vi. Sai một câu tốn
  nhiều hơn chờ thêm 0.6 s.
- **Vì sao giữ VAD 0.2:** tăng lên 0.6 chỉ cộng thêm độ trễ. Với 5 câu hỏi liền mạch này, 0.2
  chưa cắt lời lần nào.
- **Giới hạn của phép đo:** giọng hỏi là giọng tổng hợp đọc liền, ít ngập ngừng. Người thật hay
  ngừng giữa câu, nên ở phiên nói trực tiếp vẫn cần theo dõi việc bị cắt lời với `VAD_STOP_SECS=0.2`.
- **q01 sai ở cả 4 cấu hình**, nên lỗi không nằm ở STT, TTS hay VAD. Log tool cho thấy LLM tra
  "số lượng thành viên nhóm nộp bài Day 26", điểm 0.174 dưới ngưỡng 0.32, nên `found=false`.
  Câu gốc người dùng nói đạt 0.453. Đã sửa ở tool và persona (mục 3), kết quả sau sửa nằm ở
  `docs/EVALUATION.md`.
- **Latency vẫn cao:** khoảng 7.6 s, vì OpenRouter TTS chưa trả âm thanh theo từng đoạn ngắn
  (TTFB khoảng 2.7 s) và mỗi lượt cần 2 lần gọi LLM (gọi tool rồi trả lời), khoảng 1 s mỗi lần.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Có. q19 bị từ chối ở cả 4 cấu hình tuning và trong video demo; q19–q22 trong `docs/EVALUATION.md`. Offline: 4/4 câu ngoài phạm vi trả `found=false` |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | Một phần. Câu vô nghĩa "Este te la zi." (phiên `2aade6d5`) được bot hỏi lại. Nhưng khi STT nghe sai mà câu vẫn trông hợp lệ ("Video demo Trần Quê ca cẳng…", phiên `34a528af`), bot tra cứu rồi từ chối thay vì hỏi lại. Chọn STT `gpt-4o-transcribe` để giảm lỗi này |
| Người dùng ngắt lời | Bot dừng nói ngay, nghe câu mới rồi trả lời câu mới | Có. Phiên video demo `f8f7c597`: lúc 17:13:46.358 người dùng bắt đầu nói, Pipecat `broadcasting interruption`, bot dừng lúc 17:13:46.362 rồi trả lời câu mới (gia hạn 48 giờ). Hạn chế: lượt bị ngắt không có dòng `interrupted: true` trong transcript, vì `TranscriptLogger.write` bỏ qua `text` rỗng |
| Provider lỗi 401/429/timeout | Báo lỗi rõ ràng, không treo phiên, không lộ key | 401: có. `voice-agent check --online` với key sai báo "openrouter: key bị từ chối (HTTP 401)", key chỉ hiện dạng che `sk-o…test`. Cấu hình sai (`TTS_PROVIDER=foo`) báo "TTS_PROVIDER='foo' không hỗ trợ" (đã sửa lỗi `KeyError` có sẵn trong `summary()`, có test). Timeout: gặp thật một lần ở phiên `46585377` (q15): LLM qua OpenRouter không phản hồi hơn 90 s, bot im lặng và không báo lỗi. Hiện chưa có timeout nên chưa đạt hành vi mong muốn (đề xuất ở `docs/EVALUATION.md` mục 4). 429: chưa tạo được để thử. Theo code, adapter TTS trả `ErrorFrame` khi gặp `APIError` |
| Người dùng im lặng lâu | Bot im lặng chờ, không tự nói | Có theo code và log. `bot.py` không có idle timeout: sau câu chào, bot chỉ phản hồi khi VAD phát hiện giọng nói. Trong các phiên đo, khoảng lặng giữa các câu không sinh ra lượt nào. Chưa có câu nhắc kiểu "Bạn còn đó không?" |

## 6. Reproducibility

- **Phần mềm:** Python 3.12.13, `pipecat-ai` 1.18.0 (RTVI server 2.4.0, client Pipecat
  Playground v1.19.0), Windows 10 Pro 22H2 (build 19045).
- **Phần cứng và mạng khi đo:** laptop Intel Core i5-7300U 2.60 GHz, RAM 7.6 GB. Mạng gia đình ở
  Việt Nam, gọi API OpenRouter qua Internet. Latency phụ thuộc mạng và tải OpenRouter: trong một
  phiên trước đó, TTFB của `google/gemini-2.5-flash-tts` dao động 3.7–8.7 s giữa các lượt.
- **Model chốt:** `openai/gpt-4o-transcribe`, `openai/gpt-4.1-mini`,
  `google/gemini-3.8-flash-lite-tts` (giọng `Zephyr`), tất cả qua OpenRouter.
- **Lệnh:**

  ```bash
  python -m pip install -e ".[dev]"
  cp .env.example .env              # điền OPENROUTER_API_KEY
  voice-agent check --online
  voice-agent eval                  # retrieval offline
  voice-agent run                   # mở http://localhost:7860/client
  voice-agent latency logs/transcript-<session>.jsonl
  ```

- **Cách tạo số liệu:** câu hỏi là tệp WAV (giọng `Puck` của `google/gemini-2.5-flash-tts`, sinh
  một lần từ `eval/questions.json`), phát vào kênh micro WebRTC của Pipecat Playground trong
  Chrome headless qua Playwright. Câu sau chỉ phát khi bot đã nói xong câu trước. Mỗi cấu hình chạy
  một server riêng. Tệp âm thanh và log nằm trong `logs/` (không commit). Mã phiên ghi trong
  mục 4 và `docs/EVALUATION.md`.


## 7. Bonus C · Đo độ trễ tự động

Mỗi phiên tạo hai observer trong [bot.py](src/voice_agent/bot.py). Cả hai kết thúc phép
đo khi transport bắt đầu phát âm thanh của bot. Hai mốc bắt đầu trả lời hai câu hỏi khác nhau.

| Giá trị trong trường `text` của JSONL | Mốc bắt đầu | Ý nghĩa |
| --- | --- | --- |
| `user_to_bot` | Pipecat lấy thời điểm VAD xác nhận im lặng trừ `stop_secs` | Thời gian từ lúc người dùng ngừng nói, gồm cả khoảng đợi xác nhận hết lượt. Dùng cho CP4 và CP5. |
| `turn_to_bot` | Pipecat phát `UserStoppedSpeakingFrame` | Thời gian từ khi pipeline chốt lượt đến `BotStartedSpeakingFrame` đầu tiên. Dùng cho bonus C. |

`TurnLatencyObserver` kế thừa `BaseObserver` và chỉ nhận lần chuyển đầu tiên của mỗi frame
theo chiều downstream. Khi người dùng nói tiếp, observer bỏ mốc cũ đang chờ phản hồi.
Sau khi ghép cặp, observer xóa mốc bắt đầu để bỏ qua các đoạn phát tiếp theo và câu chào.

Hai trường `user_stopped_ns` và `bot_started_ns` lấy từ đồng hồ pipeline trong cùng một phiên.
`latency_seconds = (bot_started_ns - user_stopped_ns) / 1_000_000_000`. Trường `ts` là giờ
ghi bản ghi theo Unix. Thời gian truyền và phát ở loa phía trình duyệt nằm ngoài phép đo.

`voice-agent latency logs/transcript-*.jsonl` tính riêng trung bình và p90 cho mỗi loại có
dữ liệu. Với n mẫu đã sắp tăng dần, p90 lấy mẫu thứ `ceil(0.9 × n)`, đếm từ 1.
Transcript cũ chỉ đóng góp vào `user_to_bot`. Kết quả kiểm chứng nằm ở
[mục 5 của báo cáo đánh giá](docs/EVALUATION.md#5-bonus-c--đo-độ-trễ-tự-động).
