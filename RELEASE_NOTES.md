# Release v2026.02.18 (DB snapshot 2026-02-18)

Public snapshot cho dự án **Báo cáo tài chính** (Python + SQLite + FastAPI UI), kèm 2 file DB SQLite được upload dưới dạng **Release assets** (không commit vào git do giới hạn dung lượng).

## Highlights

- Pipeline tải/lưu/truy vấn dữ liệu cổ phiếu & báo cáo tài chính Việt Nam (VNSTOCK → SQLite).
- Web UI (FastAPI) để tra cứu và phân tích theo mã (ví dụ `VCB`, `HPG`, `FPT`…).
- Bộ tài liệu nghiên cứu/QA/robustness:
  - `ACADEMIC_REVIEW_OVERALL.md` (2026-02-18)
  - `ACADEMIC_SCORECARD.md`
  - `outputs/qa_report_2026-02-18.txt`
  - `outputs/robustness_suite_quality_value_2021_2025.md`

## Release assets (SQLite DB)

- `vietnam_stocks.db`
- `vietnam_stocks_liquidity_fixed_2026-02-18.db`

## Quick start (local)

```bash
pip install -r requirements.txt

# Chạy Web UI
VSW_DB_PATH="/path/to/vietnam_stocks.db" python3 scripts/cli/run_web.py --reload
```

Mở trình duyệt: `http://127.0.0.1:8008/`

## Disclaimer

Dự án phục vụ mục đích học thuật/nghiên cứu. Không phải lời khuyên đầu tư. Dữ liệu có thể thiếu/sai/lệch kỳ; vui lòng kiểm chứng với BCTC chính thức.

