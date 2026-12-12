# Sổ tay nộp bài Voice Agent Day 26

Dành cho học viên Track 3A và 3B. Nội dung được biên soạn từ [checkpoints](../CHECKPOINTS.md), [hướng dẫn nộp](../SUBMISSION.md), [quy định](../RULES.md), [tiêu chí chấm](../RUBRIC.md) và [mẫu phân công](../TEAM.md) trong repo của lab.

## Một nhóm được có bao nhiêu thành viên?

Bạn có thể làm cá nhân hoặc lập nhóm hai đến ba người.

## Cách đặt tên repo cá nhân có cần họ tên và mã sinh viên?

Mẫu tên là K5-L3B-Track3-Day26-HoTen-MSSV-VoiceAgent cho lớp L3B. Nếu học L3A, thay mã lớp tương ứng. Viết họ tên không dấu, không khoảng trắng và nối các trường bằng dấu gạch ngang.

## Nhóm ghi phân công công việc vào đâu?

Điền thành viên và vai trò trong TEAM.md. Mỗi người viết mục riêng ghi phần việc, commit hoặc file chính và điều học được.

## Ai phải nộp link lên LMS khi làm nhóm?

Từng thành viên phải tự nộp cùng đường dẫn repo của nhóm lên LMS. Nếu chỉ trưởng nhóm nộp thì các bạn còn lại được tính là chưa nộp.

## Hạn chót nộp bài tính theo múi giờ nào?

Hạn chót là 23 giờ 59 ngày làm lab, theo giờ Việt Nam, tức GMT cộng bảy.

## Ai có thể gia hạn và gia hạn tối đa bao lâu?

Coach có thể gia hạn tối đa 48 giờ. Bài nộp trễ được xử lý theo quy định của coach và chương trình.

## Knowledge base cần bao nhiêu mục hỏi đáp?

Viết ít nhất 15 mục trong knowledge/faq.md dựa trên tài liệu thật của domain đã chọn. Mỗi mục có một câu hỏi ở tiêu đề Markdown cấp hai và câu trả lời ngay bên dưới.

## Bộ eval cần mấy câu ngoài phạm vi?

Bộ eval có ít nhất 15 câu, gồm ít nhất ba câu ngoài phạm vi với trường expect bằng null. Với câu trong phạm vi, expect là tiêu đề tương ứng trong knowledge base.

## Retrieval accuracy cần đạt bao nhiêu phần trăm?

Chạy voice-agent eval để so kết quả tra cứu đầu tiên với đáp án kỳ vọng. Retrieval accuracy phải đạt ít nhất 80 phần trăm.

## Tuning phải thử mấy cấu hình và hỏi mấy câu?

Thử ít nhất ba cấu hình. Với mỗi cấu hình, hỏi lại cùng một bộ ít nhất năm câu và ghi số đo cùng nhận xét vào mục bốn của ARCHITECTURE.md.

## Đo độ trễ từ lúc nào đến lúc nào?

Bắt đầu khi người dùng ngừng nói và dừng khi nghe âm thanh đầu tiên của bot. Có thể bấm giờ khi thử và dùng log TTFB để xem từng dịch vụ mất bao lâu.

## Video demo cần quay những tình huống nào?

Quay màn hình có tiếng trong một đến hai phút. Cho thấy bot trả lời đúng một câu, từ chối một câu ngoài tài liệu và dừng khi bạn nói chen ngang.

## Chia sẻ video Google Drive với quyền xem nào?

Tải video lên Google Drive, bật quyền bất kỳ ai có đường liên kết đều xem được và dán link file vào report/README.md. Mở link trong cửa sổ ẩn danh để kiểm tra quyền xem.

## Dùng AI có phải khai báo không?

Được dùng AI để viết code và tài liệu. Khai báo tên công cụ và phần đã dùng trong report/README.md. Người nộp phải giải thích được bài của mình.

## Có thể đưa transcript và bản ghi âm vào repo không?

Chỉ trích đoạn transcript cần thiết vào docs/EVALUATION.md và xoá thông tin cá nhân trước khi đưa vào. Giữ bản ghi âm, video và transcript đầy đủ ngoài Git.

## Lỡ commit API key thì xử lý thế nào?

Thu hồi ngay khóa đã lộ ở trang của nhà cung cấp. Chỉ xóa commit vẫn để lại rủi ro vì người khác có thể đã sao chép khóa. Giữ khóa mới trong .env trên máy.

## Điểm bonus nâng cao được cộng như thế nào?

Bonus tối đa mười điểm và tổng điểm cuối cùng tối đa một trăm. Bài nâng cao cần có code, test mới và số liệu trước sau.

## Chạy baseline bằng mic cần hỏi thử bao nhiêu câu?

Trong checkpoint đầu, cài đặt agent, chạy kiểm tra key rồi hỏi thử năm câu bằng giọng nói. Ghi lại những vấn đề thực sự quan sát được.
