# P6 Stage 4 — Kiểm chứng Triển khai Docker Compose & OpenTelemetry Tracing

## 1. Kiểm tra cú pháp & cấu hình Docker Compose
- Lệnh kiểm tra trên máy chủ Windows 11 (`docker compose config --quiet`): **PASS (`exit = 0`)**.
- Các chốt bảo mật trong `Dockerfile` & `docker-compose.yml`:
  - Container gateway chạy dưới tài khoản non-root (`uid 10001`), `read_only: true`, `cap_drop: [ALL]`, `security_opt: [no-new-privileges:true]`.
  - Dùng `network_mode: service:ollama` để giữ nguyên ràng buộc chỉ gọi Ollama qua `127.0.0.1:11434`.
  - `.dockerignore` loại bỏ `.env`, `logs/`, `data/`, `.git/`, không đóng gói bí mật vào image.
  - CSDL nội thất tổng hợp (`data/furniture.db`, 16 bảng) được tạo tự động trong bước build.
- *Ghi chú môi trường:* Tại thời điểm chạy tự động trên máy host Windows, Docker Desktop GUI đã được cài đặt (`C:\Program Files\Docker\Docker\resources\bin\docker.exe`) nhưng Linux Engine daemon (`//./pipe/dockerDesktopLinuxEngine`) chưa được bật thủ công qua giao diện WSL2, nên bước build image thật sẽ chạy bằng một lệnh duy nhất khi bật Docker Desktop:
  ```bash
  WITH_OTEL=1 OTEL_ENABLED=1 docker compose up --build
  ```

## 2. Minh chứng OpenTelemetry Span thật (Content-Free)
Đã cài `requirements-otel.txt` (`opentelemetry-api`, `opentelemetry-sdk 1.42.1`) và chạy trực tiếp FastAPI app với `OTEL_ENABLED=1`, `OTEL_EXPORTER=console`. Log đầy đủ lưu tại `docs/p6/evidence/stage4-otel-console-spans.log`.

### Trích xuất 2 span thật từ log chạy máy:
1. **`GET /health` (`HTTP 200`):**
   ```json
   {
     "name": "http GET",
     "attributes": {
       "http.method": "GET",
       "http.route": "/health",
       "http.status_code": 200,
       "shield.latency_ms": 1.618
     },
     "resource": { "attributes": { "service.name": "shield-ai-gateway", "telemetry.sdk.version": "1.42.1" } }
   }
   ```
2. **`POST /v1/agent/chat` với span lồng nhau `agent.run` (`HTTP 200`):**
   ```json
   {
     "name": "agent.run",
     "attributes": {
       "shield.mode": "guarded",
       "shield.department": "CSKH",
       "shield.final_decision": "allow",
       "shield.tool_calls": 0,
       "shield.pending_actions": 0
     }
   }
   ```
**Xác minh content-free:** Không có bất kỳ nội dung prompt người dùng, kết quả SQL, nội dung email hay câu trả lời LLM nào xuất hiện trong thuộc tính span (được bảo vệ bổ sung bởi `tests/test_p6_telemetry.py`).
