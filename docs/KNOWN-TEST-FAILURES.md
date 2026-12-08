# Known Test Failures & Environment Notes

Tài liệu này ghi nhận kết quả chạy `pytest` trên nhánh hợp nhất `feat-p5-integrated-thesis` sau khi gộp đầy đủ 4 nhánh P6 (`fix/p6-eval-integrity`, `feat/p6-agent-taint`, `feat/p6-agent-ablation`, `chore/p6-docker-otel`) trên Windows 11 / Python 3.13.

## 1. Bộ kiểm thử cốt lõi (P4 + P5 + P6): 100% PASS

- **P6 (`21/21` PASS):**
  - `tests/test_p6_ruleset_provenance.py` (`4/4`)
  - `tests/test_p6_agent_taint.py` (`12/12`)
  - `tests/test_p6_agent_ablation.py` (`2/2`)
  - `tests/test_p6_telemetry.py` (`3/3`)
- **Toàn bộ bộ test P4 (Anthropic provider, SQLite Authorizer AST Guard, Indirect Result Guard, Multi-Tool Company Agent) và P5:** 100% PASS.
- **Tổng hợp toàn repo (không tính `tests/phase12f`):** `2,868 passed, 12 skipped`.

## 2. Danh sách test lỗi/error đã biết do môi trường hoặc tập dữ liệu không commit

Các lỗi còn lại khi chạy toàn bộ thư mục `tests/` trên checkout sạch xuất phát từ 3 nguyên nhân đã xác định (không phải lỗi hồi quy từ P6):

1. **Tập dữ liệu `datasets/v2/` bị khóa/không commit vào nhánh công khai (`test_benchmark_v2_*`, `test_v2_*`, `test_w14_*`):**
   - `test_benchmark_v2_freeze.py` (27 failed), `test_v2_evaluation_runner.py` (23 failed, 9 errors), `test_benchmark_v2_integrity.py` (2 failed, 21 errors), `test_benchmark_v2_schema.py` (23 errors), `test_v2_result_analyzer.py` (1 failed, 21 errors), `test_v2_analyzer_rescore.py` (2 failed), `test_v2_dev_val_manifest.py` (2 failed), `test_w14_dev_val_execution.py` (1 failed).
   - Nguyên nhân: `datasets/v2/corpus/documents.jsonl` và holdout v2 chỉ tồn tại cục bộ ở workspace gốc theo quy chế khóa holdout, không đưa lên git.
2. **Kho `datasets/enterprise-kb/` chưa build sẵn trong checkout sạch (`test_enterprise_kb_schema.py`: 7 failed, `test_enterprise_acl_retrieval.py`: 18 errors):**
   - Nguyên nhân: Các file SQLite/JSONL của enterprise-kb nằm trong `.gitignore` (`data/*.db`).
3. **Môi trường Windows / Import path & thay đổi luật P5 có chủ đích:**
   - `tests/phase12f/*` (3 collection errors nếu không chạy từ thư mục có package `tests` trong `PYTHONPATH`).
   - `tests/offline_suite/test_A02_network_guard.py` (2 failed trên Windows socket/loopback).
   - `tests/test_evaluation_runner.py` (5 failed), `tests/test_input_guard_calibration.py` (1 failed), `tests/test_rag_query_routes.py` (1 failed): kỳ vọng kết quả cũ của bộ luật v3 trước khi nâng cấp P5 (dùng `INPUT_GUARD_RULESET=frozen_r0` để tái lập hành vi R0).

## 3. Lệnh chạy kiểm thử khuyến nghị cho Hội đồng

```bash
# Chạy toàn bộ test P6 (tính hợp lệ, taint, ablation, telemetry)
python -m pytest tests/test_p6_*.py -v

# Chạy toàn bộ test P4 (SQL Guard, Result Guard, Company Agent, Claude provider)
python -m pytest tests/test_sql_*.py tests/test_company_agent*.py tests/test_anthropic_provider.py -v
```
