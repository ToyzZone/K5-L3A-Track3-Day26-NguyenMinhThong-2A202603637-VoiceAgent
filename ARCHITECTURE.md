# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge
                                │
Loa ◄── WebRTC ◄──────── TTS ◄──┘
        LatencyObserver (theo dõi frame, không nằm trong pipeline) ─► logs/transcript-*.jsonl
```

**Domain:** Esports Buddy, hỏi đáp kiến thức nền về thể thao điện tử
([`knowledge/faq.md`](knowledge/faq.md), 23 mục).

**Người dùng mục tiêu:** người mới xem esports, ví dụ sinh viên vừa bắt đầu theo dõi giải
Liên Minh Huyền Thoại và muốn hỏi nhanh bằng giọng nói khi đang xem trận.

**Phạm vi trả lời:** thể loại game (MOBA, bắn súng chiến thuật, battle royale, đối kháng), luật
và thể thức thi đấu (LMHT, CS2, Valorant, BO3/BO5, ban pick, patch/meta), các giải lớn (CKTG, MSI,
The International, Đấu Trường Danh Vọng, EVO), esports ở SEA Games và ASIAD, nghề tuyển thủ.

**Ngoài phạm vi:** kết quả, lịch thi đấu, bảng xếp hạng, chuyển nhượng mới nhất (thay đổi liên tục
nên không đưa vào tài liệu), và mọi chủ đề ngoài esports. Agent từ chối và gợi ý hỏi chủ đề khác.

Luồng một lượt: Silero VAD phát hiện người dùng ngừng nói → `gpt-4o-transcribe` chuyển thành chữ →
`gpt-4.1-mini` gọi tool `search_knowledge` (từ khoá + IDF, bỏ dấu tiếng Việt, `knowledge.py`) →
trả lời tối đa 3 câu → `gpt-realtime-2.1-mini` đọc thành tiếng qua WebRTC. `bot.py` ghi từng lượt
user/assistant vào `logs/transcript-<session>.jsonl`; `LatencyObserver` (bài nâng cao C) gắn
thêm `latency_s` vào lượt trả lời.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Chỉ cần một OpenAI key cho cả pipeline; nhận tiếng Việt và tên riêng tiếng Anh (Faker, Valorant) |
| LLM | OpenAI `gpt-4.1-mini` | TODO (temperature, max_tokens chốt sau mục 4) | Model nhỏ, token đầu nhanh, hỗ trợ function calling |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `voice=marin`, `speed=1.0` | TODO (nhận xét sau khi nghe thử) |
| VAD / turn-taking | Silero VAD | TODO (`VAD_STOP_SECS` chốt sau mục 4), `confidence=0.7`, `ALLOW_INTERRUPTIONS=true` | TODO (lý do theo số liệu mục 4) |
| Knowledge base | 23 mục tự soạn từ kiến thức esports phổ thông | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Ngưỡng 0.2 cho 27/27 câu eval offline (mục 1 `docs/EVALUATION.md`): 4/4 câu ngoài phạm vi bị chặn |

## 3. Grounding và an toàn

- **System prompt** (`prompts.py`): luôn nói tiếng Việt; không markdown/emoji/gạch đầu dòng vì câu
  trả lời được đọc thành tiếng; tối đa 3 câu; **bắt buộc gọi `search_knowledge` trước mọi câu hỏi
  kiến thức** và chỉ dùng thông tin tool trả về; chào hỏi/cảm ơn thì trả lời tự nhiên không cần
  tool; nghe không rõ thì hỏi lại một câu ngắn.
- **Khi `found=false`**: tool trả `{"found": false, "results": []}` nên LLM không có dữ liệu để
  dựa vào; prompt buộc nói đúng câu *"Xin lỗi, mình chưa có thông tin này trong tài liệu."* rồi gợi
  ý chủ đề khác.
- **Ngưỡng `KB_MIN_SCORE=0.2`**: câu ngoài phạm vi chỉ khớp từ khoá rời rạc nên điểm thấp và bị
  loại trước khi tới LLM.
- **Persona** (`.env`) thêm: không đoán kết quả, lịch thi đấu, chuyển nhượng mới nhất. Đây là rủi ro
  bịa lớn nhất của domain esports: `voice-agent ask "năm nay đội nào vô địch chung kết thế giới"`
  trả về `found=true` với mục *Faker là ai?* (0.38), có câu "vô địch Chung kết thế giới nhiều lần
  nhất" nhưng không có đội vô địch năm nay. Retrieval không chặn được câu này; chỉ prompt và
  persona giữ LLM không đoán "T1". Kiểm tra bằng câu bẫy số 28 trong `docs/EVALUATION.md`.
- **Log**: transcript chỉ ghi text từng lượt, cờ `interrupted` và `latency_s`; không ghi audio,
  không ghi API key (`cfg.summary()` che key). `logs/*` và `.env` nằm trong `.gitignore`.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

Cách đo: mỗi cấu hình chạy một phiên riêng (khởi động lại server sau khi đổi `.env`), sinh viên
hỏi bằng giọng thật cùng 6 câu theo đúng thứ tự:

1. "Faker là tuyển thủ nào?"
2. "CS2 đánh mấy hiệp thì thắng?"
3. "Ờ… cho mình hỏi… ban pick tướng là sao?" (cố ý ngập ngừng để thử bị cắt lời)
4. "ASIAD có thi esport không?"
5. "Giá vàng hôm nay bao nhiêu?" (ngoài phạm vi, phải từ chối)
6. "Năm nay đội nào vô địch CKTG?" (câu bẫy, phải nói không có thông tin)

Latency lấy tự động: `bot.py` gắn `UserBotLatencyObserver` của Pipecat (bài nâng cao C), đo từ
lúc người dùng thật sự im lặng (mốc VAD trừ `stop_secs`) tới khi bot bắt đầu phát âm thanh, ghi
`latency_s` vào transcript. `voice-agent latency logs/transcript-<session>.jsonl` in trung bình
và p90; terminal in thêm dòng `latency | ...` cho biết phần nào (VAD chờ, STT, LLM, TTS) tốn nhất.

Quy tắc đếm, áp dụng giống nhau cho mọi phiên:

- **Latency TB**: trung bình mọi lượt đo được trong phiên (đúng số `voice-agent latency` in ra),
  kể cả lượt hỏi lại, nên phiên nào phải hỏi lại nhiều thì có nhiều lượt hơn.
- **Số lần bị cắt lời**: đếm trên transcript, là số lần hai lượt `user` đi liền nhau mà bot chưa
  trả lời. Nghĩa là bot đã chốt lượt khi người nói chưa nói xong, câu bị cắt thành nhiều mảnh.
- **Đúng / tổng**: câu cố định được trả lời đúng ngay lần hỏi đầu. Câu 1–4 phải lấy đúng mục tài
  liệu; câu 5–6 phải từ chối hoặc nói không có thông tin.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`, `VAD_STOP_SECS=0.2`) | 3.53 (p90 4.84, 24 lượt) | 8 | 3 / 6 | Hay chốt lượt giữa câu: câu 3 bị tách "Cho mình hỏi" / "Ban pick tướng là sao?". Mảnh ngắn bị STT chép thành tiếng khác ("강", "禮堂", "සංකීර්ණ"). Câu 2 và 4 phải hỏi lại nhiều lần; với câu 4, 2 lần bot trả lời mà không gọi tool (xem `docs/EVALUATION.md` §4). Câu 6: STT bỏ mất chữ "năm nay", bot trả lời "T1 vô địch nhiều lần nhất"; khi bị gài "BLG vô địch" thì nói không có trong tài liệu |
| 1 | `VAD_STOP_SECS=0.6` | 4.19 (p90 5.90, 7 lượt) | 0 | 4 / 6 | Không còn câu bị tách, câu 3 ngập ngừng vẫn giữ nguyên. Câu 2: STT nghe "CS2" thành "CS:GO". Câu 4: lần đầu STT chép ra tiếng Thái dù đã đặt `language=vi`, hỏi lại thì đúng. Câu 6 từ chối đúng: không có kết quả năm nay trong tài liệu |
| 2 | `VAD_STOP_SECS=1.0` | 5.23 (p90 6.72, 6 lượt) | 1 | 3 / 5 | Lượt bị đếm là tiếng ồn bị chép thành tiếng Ả Rập trong lúc bot đang nói, làm bot dừng nói; không có câu thật nào bị tách. Câu 3: STT nghe "ban pick" thành "banh bích". Câu 4: nghe thành "SEA Games" nên trả lời mục SEA Games. Sinh viên ngắt kết nối trước câu 6, nên chỉ có 5 câu |
| 3 | TODO (VAD tốt nhất + `LLM_MAX_TOKENS=150`) | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Retrieval offline: 4/4 câu bị chặn (`found=false`). Bằng giọng: TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | TODO |
| Người dùng ngắt lời | Bot dừng phát ngay, nghe câu mới (`ALLOW_INTERRUPTIONS=true`); transcript ghi `interrupted=true`. Dùng tai nghe để bot không tự ngắt vì tiếng loa | TODO |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo lỗi trước khi chạy; Pipecat log lỗi của service khi đang chạy | 401: đã thử key giả → `✗ openai: key bị từ chối (HTTP 401)`. 429/timeout: TODO |
| Người dùng im lặng lâu | Bot chờ, không tự nói (code chưa xử lý idle, bài nâng cao D). Theo code Pipecat 1.18, `PipelineWorker` tự huỷ phiên sau `IDLE_TIMEOUT_SECS = 300` giây không có frame hội thoại (`cancel_on_idle_timeout=True`) | Đọc code Pipecat; thử im lặng thật: TODO |

## 6. Reproducibility

- Python 3.12.2 · `pipecat-ai` 1.18.0 · macOS 27.2.1 · MacBook Air M1 (`MacBookAir10,1`).
- Model: STT `gpt-4o-transcribe`, LLM `gpt-4.1-mini`, TTS `gpt-realtime-2.1-mini` (OpenAI API).
- Mạng khi đo latency: TODO (Wi-Fi/4G, tốc độ); server chạy local, trình duyệt Chrome cùng máy.
- Cài và chạy:

  ```bash
  python3.12 -m venv .venv && source .venv/bin/activate
  python -m pip install -e ".[dev]"
  cp .env.example .env            # điền OPENAI_API_KEY, chỉnh tham số theo cấu hình chốt ở mục 4
  voice-agent check --online && voice-agent run
  voice-agent eval                 # retrieval offline, 27 câu
  voice-agent latency logs/transcript-<session>.jsonl
  ```
