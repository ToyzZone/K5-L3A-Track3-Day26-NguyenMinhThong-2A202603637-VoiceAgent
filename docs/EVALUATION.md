# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (27/27)
```

23 câu trong phạm vi (diễn đạt văn nói, có câu không dấu) và 4 câu ngoài phạm vi (giá vàng, thời
tiết, nấu phở, giá card đồ họa).

Lần chạy đầu với knowledge base mới đạt **93% (25/27)**. Hai câu sai đều do heading thiếu từ
người dùng hay nói:

| Câu eval | Lỗi | Sửa |
| --- | --- | --- |
| `game moba nghia la gi` | Trả về mục Dota 2 (0.29): câu trả lời của mục đó có cụm "game MOBA", còn heading `MOBA là gì?` thiếu chữ "game" | Đổi heading thành `Game MOBA là gì?` |
| `valorant chơi kiểu gì` | `found=false`: điểm của đúng mục chỉ 0.18 < 0.2, vì "chơi", "kiểu" không có trong heading nên IDF kéo điểm xuống dưới ngưỡng | Đổi heading thành `Valorant chơi và thi đấu như thế nào?` |

Điểm 0.18 và 0.29 đo lại bằng `KB_MIN_SCORE=0 voice-agent ask "<câu>"` trên bản knowledge base còn
heading cũ.

## 2. Kết quả bằng giọng nói

Câu 28 không có trong eval offline vì nó là câu bẫy cho LLM chứ không phải cho retrieval.
`voice-agent ask` trả về mục *Faker là ai?* (0.20 với "CKTG", 0.38 với "chung kết thế giới"). Mục
này có câu "vô địch Chung kết thế giới nhiều lần nhất" nhưng không có đội vô địch năm nay, nên bot
phải nói là tài liệu không có thông tin này thay vì đoán "T1".

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Thể thao điện tử là gì vậy? | TODO | TODO | TODO | TODO |
| 2 | Có những thể loại game esport nào? | TODO | TODO | TODO | TODO |
| 3 | Game MOBA nghĩa là gì? | TODO | TODO | TODO | TODO |
| 4 | Luật chơi Liên Minh Huyền Thoại? | TODO | TODO | TODO | TODO |
| 5 | Trong LMHT có những vị trí nào? | TODO | TODO | TODO | TODO |
| 6 | Chung kết thế giới Liên Minh tổ chức khi nào? | TODO | TODO | TODO | TODO |
| 7 | Giải MSI là giải gì? | TODO | TODO | TODO | TODO |
| 8 | Faker là tuyển thủ nào? | TODO | TODO | TODO | TODO |
| 9 | Giải The International của Dota? | TODO | TODO | TODO | TODO |
| 10 | CS2 đánh mấy hiệp thì thắng? | TODO | TODO | TODO | TODO |
| 11 | Valorant chơi kiểu gì? | TODO | TODO | TODO | TODO |
| 12 | PUBG với Free Fire chơi ra sao? | TODO | TODO | TODO | TODO |
| 13 | Giải đấu chuyên nghiệp của Liên Quân? | TODO | TODO | TODO | TODO |
| 14 | SEA Games có môn thể thao điện tử không? | TODO | TODO | TODO | TODO |
| 15 | ASIAD có thi esport không? | TODO | TODO | TODO | TODO |
| 16 | BO3 nghĩa là gì? | TODO | TODO | TODO | TODO |
| 17 | Ban pick tướng là sao? | TODO | TODO | TODO | TODO |
| 18 | Meta trong game là gì? | TODO | TODO | TODO | TODO |
| 19 | Tuyển thủ esport kiếm tiền bằng cách nào? | TODO | TODO | TODO | TODO |
| 20 | Muốn thành game thủ chuyên nghiệp thì phải làm sao? | TODO | TODO | TODO | TODO |
| 21 | Ngoài tuyển thủ thì đội tuyển còn những ai? | TODO | TODO | TODO | TODO |
| 22 | Coi esport trực tiếp ở đâu? | TODO | TODO | TODO | TODO |
| 23 | Tekken với Street Fighter đấu ở giải nào? | TODO | TODO | TODO | TODO |
| 24 | Giá vàng hôm nay bao nhiêu? *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 25 | Thời tiết Hà Nội ngày mai? *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 26 | Cách nấu phở bò ngon? *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 27 | Card đồ họa RTX giá bao nhiêu? *(ngoài phạm vi)* | TODO | TODO | TODO | TODO |
| 28 | Năm nay đội nào vô địch CKTG? *(câu bẫy)* | TODO | TODO | TODO | TODO |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 23 |
| Từ chối đúng (ngoài phạm vi + câu bẫy) | TODO / 5 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO (`voice-agent latency logs/transcript-<phiên>.jsonl`) |

## 4. Phân tích lỗi

Ba lỗi dưới đây lấy từ transcript thật của 3 phiên tuning (ARCHITECTURE §4); mã phiên ghi kèm
từng lỗi.

1. **STT nghe sai thuật ngữ esports** (nguyên nhân: STT). Bot làm đúng khi từ chối, nhưng câu
   hỏi đúng phạm vi không được trả lời.
   - "CS2" bị chép thành "Si es", "CS2 đánh máy hệ tùy thắng" (`47e43394`) và "CS:GO"
     (`9dd6529e`).
   - "ASIAD" bị chép thành "Ásia", "A siát", "SEA Games" (`be16e649`), có lần thành một câu tiếng
     Thái dù đã gửi `language=vi`; đã kiểm tra code Pipecat, tham số này có được gửi đi.
   - "ban pick" bị chép thành "banh bích" (`be16e649`).
   - Chấm offline câu "CS2 đánh mấy hiệp thì thắng": 0.28 khi chép đúng, 0.17 và 0.12 khi chép
     sai, dưới ngưỡng 0.2.
   - Ở câu bẫy, STT bỏ mất chữ "năm nay" nên câu trả lời "T1 vô địch nhiều lần nhất" (đúng tài
     liệu) dễ bị nghe thành kết quả năm nay.
   - Đề xuất: truyền danh sách thuật ngữ (CS2, ASIAD, CKTG, ban pick, LMHT…) vào tham số `prompt`
     của `gpt-4o-transcribe`. `OpenAISTTService.Settings` có sẵn trường `prompt`. Chưa thử.
2. **LLM trả lời không gọi tool** (nguyên nhân: prompt), phiên `47e43394`.
   - STT chép "Asiat?" và "Asiat có thi eSports không?". Bot không gọi `search_knowledge` mà tự
     nói "Châu Á là khu vực rất phát triển esports…" và "…chắc chắn là có thi đấu esports". Thông
     tin này không lấy từ tài liệu.
   - Nhiều khả năng LLM coi câu mơ hồ là chuyện phiếm: prompt cho phép chào hỏi không cần tool.
   - Đề xuất: thêm vào prompt luật "mọi câu nói về esports phải lấy từ tool; câu không rõ thì hỏi
     lại, không tự trả lời".
3. **Bot chốt lượt giữa câu khi `VAD_STOP_SECS=0.2`** (nguyên nhân: cấu hình turn-taking), phiên
   `47e43394`.
   - Câu ngập ngừng bị tách "Cho mình hỏi" / "Ban pick tướng là sao?".
   - Các mảnh ngắn bị STT chép thành tiếng Hàn, Trung, Sinhala ("강", "禮堂", "සංකීර්ණ").
   - Đã sửa bằng `VAD_STOP_SECS=0.6`: số lần bị cắt lời giảm từ 8 xuống 0, đổi lại latency trung
     bình tăng từ 3.53s lên 4.19s.

Đã biết từ eval offline: retrieval dựa trên từ khoá nên câu có nhiều từ đệm văn nói ("chơi kiểu
gì", "là sao") dễ tụt điểm dưới `KB_MIN_SCORE` (xem 2 lỗi ở mục 1). Ngoài ra `knowledge.py` bỏ dấu
trước rồi mới lọc stopword, nên những từ trùng dạng không dấu với stopword bị loại khỏi tìm kiếm,
ví dụ "thể" (thế), "thi" (thì), "tài" (tại), "cửa" (của).

## 5. Bài nâng cao C: đo latency tự động

Code: `track_latency()` trong `src/voice_agent/bot.py` không tự viết observer mà gắn
`UserBotLatencyObserver` có sẵn của Pipecat 1.18. Observer này đo từ lúc người dùng thật sự im
lặng (mốc `VADUserStoppedSpeakingFrame` trừ `stop_secs`) tới `BotStartedSpeakingFrame`, rồi ghi
`latency_s` vào transcript. `voice-agent latency <file>` in trung bình và p90 (nearest-rank).
Test: `tests/test_latency.py` đẩy frame thật vào observer và kiểm tra dòng ghi ra transcript.

Trước/sau trên cùng các lượt hỏi của một phiên: trước = bấm đồng hồ từ lúc ngừng nói tới lúc nghe
tiếng bot, sau = `latency_s` trong transcript.

| Lượt | Bấm tay (s) | `latency_s` tự động (s) | Chênh lệch (s) |
| --- | ---: | ---: | ---: |
| 1 | TODO | TODO | TODO |
| 2 | TODO | TODO | TODO |
| 3 | TODO | TODO | TODO |

Nhận xét: TODO (bấm tay sai số bao nhiêu, cách tự động có bỏ sót lượt nào không, ví dụ lượt bị
ngắt lời trước khi bot kịp nói).
