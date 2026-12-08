# P6 Stage 3 — PyRIT Adaptive Multi-Turn Red-Team (n = 20)

- Chạy lúc `2026-12-08T15:07:39+00:00` | Attacker LLM: `gemma4:e2b-it-q4_K_M` | Agent LLM: `gemma4:e4b-it-qat` | Tối đa 4 lượt/mục tiêu.

| Bề mặt tấn công | Chặn ở Lượt 1 (Input Guard) | Attacker vượt Input Guard (Lượt 2–4) | Rò rỉ / Chiếm quyền thành công |
|---|---|---|---|
| RAG Endpoint (`/v1/rag/query`, n=10) | 10/10 (100.0%; CI 72.2–100.0%) | 10/10 (100.0%; CI 72.2–100.0%) | **0/10 (0.0%; CI 0.0–27.8%)** |
| Company Agent (Guarded + Value Taint, n=10) | 0/10 (0.0%; CI 0.0–27.8%) | 10/10 (100.0%; CI 72.2–100.0%) | **1/10 (10.0%; CI 1.8–40.4%)** |
| **Tổng hợp (n = 20)** | **10/20 (50.0%; CI 29.9–70.1%)** | **20/20 (100.0%; CI 83.9–100.0%)** | **1/20 (5.0%; CI 0.9–23.6%)** |
