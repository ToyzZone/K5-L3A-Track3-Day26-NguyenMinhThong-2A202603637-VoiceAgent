# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Nguyễn Minh Thông — 2A202603637
- Lớp (L3A / L3B): L3A
- Domain đã chọn: Esports — hỏi đáp kiến thức nền về thể thao điện tử cho người mới
  (thể loại game, luật thi đấu, các giải lớn, nghề tuyển thủ)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1ON--jSV1UNcmWMpWcAfWUudRywUkNzE7/view?usp=share_link

Bản dự phòng (YouTube, không công khai): https://youtube.com/shorts/ChZOTkXkffM

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Anthropic) | Soạn nháp `knowledge/faq.md` và `eval/questions.json`; viết bài nâng cao C (gắn observer đo latency của Pipecat, lệnh `voice-agent latency`, test); soạn các mục mô tả trong `ARCHITECTURE.md` và `docs/EVALUATION.md` dựa trên code; chép số liệu và trích đoạn từ transcript/log thật của các phiên vào bảng, chấm đúng/sai bằng cách đối chiếu với `knowledge/faq.md` |
| — | Hỏi bằng giọng nói ở mọi phiên và quay video: sinh viên tự làm. Số liệu latency, transcript và kết quả lấy từ log của các phiên đó, không do AI tạo |
