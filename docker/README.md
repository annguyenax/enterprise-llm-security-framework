# docker/ — chạy Shield AI bằng Docker Compose (P6)

```bash
docker compose up --build                  # gateway (mock provider) + Ollama
LLM_PROVIDER=ollama docker compose up      # dùng model local (tự pull qwen3:4b-instruct)
WITH_OTEL=1 OTEL_ENABLED=1 docker compose up --build   # bật tracing (in span ra stdout)
```

Gateway: <http://127.0.0.1:8000> (`/health`, `/docs`). Chỉ bind vào 127.0.0.1.

| Thiết kế | Lý do |
|---|---|
| Gateway dùng `network_mode: service:ollama` | Ollama provider chỉ cho phép `127.0.0.1`; dùng chung network namespace thì không phải nới lỏng kiểm tra này |
| User không phải root (uid 10001), `read_only`, `cap_drop: ALL`, `no-new-privileges` | Giảm bề mặt tấn công của container |
| `logs/` và `data/` là named volume | Audit log và workspace DB tồn tại qua các lần khởi động lại; root FS vẫn read-only |
| `.env` không được copy vào image (`.dockerignore`) | Không đóng gói bí mật; cấu hình qua biến môi trường |
| CSDL nội thất tổng hợp được build lúc build image | Demo SQL agent chạy được ngay |

Ollama provider kiểm tra định danh model (digest, quantization). Với model không nằm trong
danh sách pin sẵn, đặt `OLLAMA_MODEL_DIGEST` / `OLLAMA_MODEL_QUANTIZATION` (lấy từ `ollama list` / `/api/tags`).

## OpenTelemetry (tuỳ chọn, mặc định tắt)
- Gói: `requirements-otel.txt` (`opentelemetry-api`, `opentelemetry-sdk`); chỉ cài khi `WITH_OTEL=1`.
- `OTEL_ENABLED=1` bật tracing; `OTEL_EXPORTER=console|otlp` (otlp cần thêm `opentelemetry-exporter-otlp-proto-http`).
- Span: một span mỗi request HTTP (route, status, latency) và `agent.run` (mode, department, final decision,
  số tool call, số hành động chờ duyệt). **Không** ghi prompt, tài liệu, dòng dữ liệu hay câu trả lời
  (`tests/test_p6_telemetry.py` kiểm tra điều này).
- Không cài gói hoặc không bật thì gateway chạy y như cũ.
