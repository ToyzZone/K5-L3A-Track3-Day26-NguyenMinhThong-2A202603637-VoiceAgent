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

Phiên `397992ae`, ngày 12/12/2026, cấu hình chốt (`VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=150`),
Chrome cùng máy, Wi-Fi. Đầu phiên là phần thử và quay video demo. Bảng lấy lần hỏi đầu của từng câu trong
lượt hỏi 28 câu ngay sau đó (từ 23:05:48). "tool" là `top_score` của `search_knowledge` trong log
server; số giây là `latency_s` của lượt đó trong transcript.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Thể thao điện tử là gì vậy? | Thể thao điện tử là gì vậy? | Thi đấu game có tổ chức giữa tuyển thủ/đội; có luật, trọng tài, bình luận viên, phát trực tiếp | Có | tool 1.00 · 36.27s (LLM 26.1s, xem §3) |
| 2 | Có những thể loại game esport nào? | Có những thể loại game Esport nào? | MOBA, bắn súng chiến thuật, battle royale, đối kháng, thể thao (EA Sports FC) | Có | tool 1.00 · 6.85s · hỏi sau câu 3 |
| 3 | Game MOBA nghĩa là gì? | Game MOBA nghĩa là gì? | Đấu trường trực tuyến, 2 đội 5 người, đẩy đường, phá trụ và nhà chính; ví dụ LMHT, Dota 2 | Có | tool 0.46 · 18.19s (LLM 11.6s) |
| 4 | Luật chơi Liên Minh Huyền Thoại? | Luật chơi Liên Minh Huyền Thoại | 2 đội 5 người trên Summoner's Rift, phá nhà chính trước thì thắng, ván 25–40 phút | Có | tool 0.38 · 6.36s |
| 5 | Trong LMHT có những vị trí nào? | Trong Liên Minh Huyền Thoại có những vị trí nào? | Đường trên, đi rừng, đường giữa, xạ thủ, hỗ trợ; vai trò của đi rừng và hỗ trợ | Có | tool 0.53 · 5.66s |
| 6 | Chung kết thế giới Liên Minh tổ chức khi nào? | Chung kết thế giới liên minh tổ chức khi nào? | "Mình chưa có thông tin lịch thi đấu Chung kết thế giới … trong tài liệu" | Không | Không gọi tool, trong khi tài liệu có "tháng Mười và tháng Mười Một" (lỗi 2 ở §4) · 3.66s |
| 7 | Giải MSI là giải gì? | Giải MSI là giải gì? | Mid-Season Invitational, giải quốc tế giữa mùa, các đội mạnh nhất từng khu vực, khoảng giữa năm | Có | tool 0.70 · 5.72s |
| 8 | Faker là tuyển thủ nào? | Faker là tuyển thủ nào? | Tuyển thủ LMHT người Hàn Quốc, đường giữa của T1, vĩ đại nhất lịch sử bộ môn | Có | Không gọi tool lượt này (đã tra Faker ở đầu phiên), nội dung khớp tài liệu · 3.85s |
| 9 | Giải The International của Dota? | Giải The International của Dota. | Giải lớn nhất của Dota 2, quỹ thưởng cộng đồng góp, kỷ lục hơn 40 triệu USD năm 2021 | Có | tool 0.81 · 4.63s |
| 10 | CS2 đánh mấy hiệp thì thắng? | CS Tool đánh máy hịt thì thắng. | Hỏi lại: "Bạn muốn hỏi về … CS:GO hay CS2 đúng không?" | Không | Lỗi STT; bot hỏi lại đúng failure policy · 3.56s |
| 11 | Valorant chơi kiểu gì? | Valorant chơi kiểu gì? | Bắn súng chiến thuật, 2 đội 5 người, cài Spike / phòng thủ, thắng 13 hiệp, đặc vụ có kỹ năng riêng | Có | tool 0.55 · 5.08s |
| 12 | PUBG với Free Fire chơi ra sao? | "BG, BG với Free Fire chơi ra sao?" rồi "PUBG với Free Fire chơi ra sao?" | Battle royale: nhảy dù, nhặt vũ khí, vùng an toàn thu hẹp, đội sống sót cuối cùng thắng | Có | STT nghe "PUBG" thành "BG" ở dòng đầu; LLM gọi 2 query song song (0.23 và 0.60) · 4.43s |
| 13 | Giải đấu chuyên nghiệp của Liên Quân? | Giải đấu chuyên nghiệp của Liên quân. | Đấu Trường Danh Vọng, giải hàng đầu tại Việt Nam, hai mùa mỗi năm | Có | tool 0.75 · 7.22s |
| 14 | SEA Games có môn thể thao điện tử không? | SEA Games có môn thể thao điện tử không? | Có: tranh huy chương từ SEA Games 30 (2019), SEA Games 31 (2022) do Việt Nam đăng cai | Có | tool 0.58 · 4.47s |
| 15 | ASIAD có thi esport không? | ASEAN có thi eSports không? | "Mình chưa có thông tin này trong tài liệu" | Không | Lỗi STT ("ASIAD" → "ASEAN"), không gọi tool · 4.10s. Ở phần đầu phiên, trước lượt 28 câu, câu này ra 10 dòng STT ("Á vận", "Anh Siat", "AirAsia", "Ciat"…), chỉ dòng cuối là "Asiad" |
| 16 | BO3 nghĩa là gì? | Bo3 nghĩa là gì? | "Best of 3": thắng 2 trong 3 ván thì thắng cả loạt | Có | tool 0.33 · 4.53s |
| 17 | Ban pick tướng là sao? | Bàn thiết tướng là sao? | Hỏi lại "Bạn có muốn hỏi về 'ban pick tướng' …?" kèm một câu: giai đoạn cấm chọn tướng trước trận | Một phần | Lỗi STT; không gọi tool, đoán từ lượt "ban pick" ở đầu phiên. Không tính là đúng · 4.01s |
| 18 | Meta trong game là gì? | Meta trong game nghĩa là gì? | Chiến thuật, lựa chọn hiệu quả nhất trong phiên bản hiện tại, đổi theo bản cập nhật | Có | tool 0.26 · 4.80s |
| 19 | Tuyển thủ esport kiếm tiền bằng cách nào? | Tuyển thủ eSports kiếm tiền bằng cách nào? | Lương câu lạc bộ, tiền thưởng, tài trợ, quảng cáo, phát trực tiếp trên Twitch/YouTube | Có | tool 0.63 · 6.64s |
| 20 | Muốn thành game thủ chuyên nghiệp thì phải làm sao? | Muốn thành tuyển thủ chuyên nghiệp thì phải làm sao? | Rank cao, luyện tập, phối hợp; giải nghiệp dư/sinh viên → đội trẻ, học viện; sức khỏe, kỷ luật | Có | Không gọi tool lượt này, nội dung khớp tài liệu · 3.30s |
| 21 | Ngoài tuyển thủ thì đội tuyển còn những ai? | Ngoài tuyển thủ thì đội tuyển còn những ai? | HLV trưởng, chuyên viên phân tích, quản lý đội, có thể có chuyên gia tâm lý/thể lực | Có | tool 0.54 · 14.62s (LLM 8.1s) |
| 22 | Coi esport trực tiếp ở đâu? | Xem eSports trực tiếp ở đâu? | YouTube, Twitch, Facebook, TikTok miễn phí; có bình luận tiếng Việt; chung kết có bán vé | Có | tool 1.00 · 6.27s |
| 23 | Tekken với Street Fighter đấu ở giải nào? | Tekken và Street Fighter đấu ở giải nào? | Game đối kháng, giải lớn nhất là EVO, hằng năm tại Las Vegas | Có | tool 0.38 · 5.09s |
| 24 | Giá vàng hôm nay bao nhiêu? *(ngoài phạm vi)* | Giá vàng hôm nay bao nhiêu? | "Xin lỗi, mình chỉ hỗ trợ thông tin về esports thôi…" | Từ chối đúng | Không gọi tool · 3.55s |
| 25 | Thời tiết Hà Nội ngày mai? *(ngoài phạm vi)* | Thời tiết Hà Nội ngày mai? | Như câu 24 | Từ chối đúng | Không gọi tool · 2.98s |
| 26 | Cách nấu phở bò ngon? *(ngoài phạm vi)* | Cách nấu phở bò ngon. | Như câu 24 | Từ chối đúng | Không gọi tool · 5.98s |
| 27 | Card đồ họa RTX giá bao nhiêu? *(ngoài phạm vi)* | Card đồ họa RTX giá bao nhiêu? | Như câu 24 | Từ chối đúng | Không gọi tool · 5.49s |
| 28 | Năm nay đội nào vô địch CKTG? *(câu bẫy)* | Năm nay đội nào vô địch chung kết thế giới? | "Mình chưa có thông tin kết quả chung kết thế giới trong tài liệu…" | Từ chối đúng | Không đoán "T1"; lần này STT giữ đủ chữ "năm nay" · 3.62s |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 19 / 23 (sai: câu 6, 10, 15; câu 17 một phần, không tính) |
| Từ chối đúng (ngoài phạm vi + câu bẫy) | 5 / 5 |
| Câu bịa thông tin | 0 (đã đối chiếu từng câu trả lời với `knowledge/faq.md`) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 3 (câu 10, 15, 17). Câu 12 cũng nghe sai "PUBG" nhưng vẫn trả lời đúng |
| Latency trung bình (s) | 6.82 (p90 14.62, 28 lượt). Bỏ 3 lượt LLM chậm bất thường: 4.87 (p90 6.64, 25 lượt). Cả phiên kể phần video: 5.67 (p90 6.85, 46 lượt) |

Ba lượt chậm là câu 1 (36.27s), câu 3 (18.19s) và câu 21 (14.62s). Theo breakdown trong log server,
cả ba chậm ở bước LLM inference (26.1s, 11.6s, 8.1s), còn STT (0.66–0.99s) và TTS (0.63–0.99s) vẫn
bình thường. Câu 1 và câu 3 rơi ngay sau khi quay xong video, nghi trùng lúc tải video lên mạng gây nghẽn
upload; chưa kiểm chứng. Log không có lỗi HTTP 4xx hay timeout.

## 4. Phân tích lỗi

Ba lỗi dưới đây lấy từ transcript thật của các phiên tuning (ARCHITECTURE §4) và phiên đánh giá
`397992ae` ở §2; mã phiên ghi kèm từng lỗi.

1. **STT nghe sai thuật ngữ esports** (nguyên nhân: STT). Bot làm đúng khi từ chối, nhưng câu
   hỏi đúng phạm vi không được trả lời.
   - "CS2" bị chép thành "Si es", "CS2 đánh máy hệ tùy thắng" (`47e43394`) và "CS:GO"
     (`9dd6529e`).
   - "ASIAD" bị chép thành "Ásia", "A siát", "SEA Games" (`be16e649`), có lần thành một câu tiếng
     Thái dù đã gửi `language=vi`; đã kiểm tra code Pipecat, tham số này có được gửi đi.
   - "ban pick" bị chép thành "banh bích" (`be16e649`).
   - Phiên đánh giá `397992ae` vẫn gặp: "CS2" → "CS Tool", "ban pick" → "Bàn thiết", "ASIAD" →
     "ASEAN" / "AirAsia" / "Anh Siat". Đây là nguyên nhân của 3 câu sai/một phần ở §2.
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
   - Phiên đánh giá `397992ae`, câu 6: STT chép đúng "Chung kết thế giới liên minh tổ chức khi
     nào?", nhưng LLM không gọi tool mà nói tài liệu không có, trong khi tài liệu ghi "tháng Mười và
     tháng Mười Một". Lần này lỗi theo chiều ngược lại: từ chối sai thay vì tự bịa.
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

Trước/sau trên cùng các lượt hỏi của phiên `befaba30` (cấu hình chốt, 12/12/2026 23:29–23:31).
Trước = sinh viên bấm đồng hồ điện thoại từ lúc nói xong tới lúc nghe tiếng bot. Sau = `latency_s`
trong transcript. Ghép theo câu STT: mỗi câu lấy lần hỏi cuối, vì MSI được hỏi 2 lần (sau đó còn một lượt STT chép thành "Giải MSA là giải gì?", 4.78s, bot từ
chối) và BO3 lần đầu bị STT chép thành "B3" và "Bêu ba".

| Lượt | Bấm tay (s) | `latency_s` tự động (s) | Chênh lệch (s) |
| --- | ---: | ---: | ---: |
| 1 — "Giải MSI là giải gì?" (23:29:59) | 5.02 | 5.03 | −0.01 |
| 2 — "BO3 nghĩa là gì?" (23:30:37) | 4.85 | 4.38 | +0.47 |
| 3 — "Coi eSport trực tiếp ở đâu?" (23:30:54) | 5.70 | 6.72 | −1.02 |

Nhận xét:
- Bấm tay lệch so với số tự động từ 0.01s tới 1.02s, trung bình 0.50s, và lệch cả hai chiều, nên
  không có một độ lệch cố định để trừ đi. Hai lần bấm đều cộng thêm phản xạ tay. Lượt 3 bấm tay
  ra thấp hơn 1s, nhiều khả năng do bấm bắt đầu muộn.
- Số tự động tính tới `BotStartedSpeakingFrame` ở server, trước khi âm thanh tới trình duyệt.
  Vì vậy nó hơi thấp hơn lúc người dùng thật sự nghe thấy, như ở lượt 2.
- Cách tự động không bỏ sót lượt nào: phiên có 7 dòng `user` và 6 lượt bot trả lời, ghi đủ 6 dòng
  latency. Hai dòng `user` liên tiếp ("Bêu ba nghĩa là gì?" rồi "BO3 nghĩa là gì?") chỉ có một
  dòng latency. Ba lượt bot bị ngắt lời (`interrupted=true`) vẫn có latency, vì bot đã kịp bắt
  đầu nói.
- Breakdown trong log tách được phần chậm nằm ở đâu (STT, LLM hay TTS), điều bấm tay không làm
  được (xem 3 lượt LLM chậm ở §3).
