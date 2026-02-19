# Bảng điểm học thuật dự án — 2026-02-18

## 1) Kết luận nhanh (Academic Score)

**Điểm tổng (end-to-end, tính cả giới hạn dữ liệu hiện tại): 92/100**  

- **(A) Hàm tính toán & phương pháp nghiên cứu:** **64/70**
- **(B) Biểu đồ & truyền đạt thông tin:** **28/30**

**Xếp hạng:** *Research‑grade dưới data limits hiện tại (có kiểm chứng & backtest), nhưng vẫn còn hạn chế corporate actions (split/rights) và survivorship*.

**Điểm nghẽn lớn nhất hiện tại (không phải code thuần):**
1) **Data semantics “khó” ở thanh khoản (raw DB)**: `liabilities_current` trong `balance_sheet` thường không đáng tin; dự án đã chuyển sang **derive** `liabilities_current = liabilities_total - liabilities_non_current` khi cần. Raw DB vẫn có outlier cao, nhưng “effective semantics” đã giảm mạnh (QA WARN).  
   - Đã có **offline repair script** để tạo DB bản “liquidity-fixed” giúp raw outliers giảm mạnh (phục vụ cả QA + người dùng/analyst).
2) **Annual statement bị trùng nặng** (`quarter IS NULL` nhiều dòng cho 1 (symbol,year)) → bắt buộc phải có annual selection deterministic; dự án đã bổ sung **provenance/audit** (selected_row_id, candidate_count, selection_reason) để kiểm chứng.  
3) **Total return & corporate actions**: dự án đã nâng lên mức **cash‑dividend‑adjusted total return** (từ `events.DIV`) + guardrails (liquidity/staleness/TC), nhưng **chưa** có điều chỉnh split/bonus/rights một cách đầy đủ.
4) **Survivorship bias**: DB hiện chưa cung cấp `delisted_date/status` đáng tin cậy; cần công bố rõ risk survivorship nếu universe thiếu mã đã hủy niêm yết.

**Bằng chứng QA (đã chạy trên DB hiện tại):** `outputs/qa_report_2026-02-18_after_provenance.txt`  
Tóm tắt: 9 checks → **PASS 3, WARN 6, FAIL 0**.  
- `liquidity_extremes`: raw outlier cao (**63.82%**) nhưng **effective (derived)** outlier chỉ **3.16%**.  

**Nếu dùng DB bản “liquidity-fixed” (repair offline):** `outputs/qa_report_2026-02-18_liquidity_fixed.txt`  
- `liquidity_extremes`: raw outlier giảm xuống **3.16%** (bằng effective rate).

---

## 2) Thang điểm & nguyên tắc chấm

- Thang điểm 0–100, chia 2 trụ cột theo đúng tiêu chí học thuật của dự án:
  - **(A) Phương pháp & tính toán (70 điểm):** đúng toán, đúng nghĩa dữ liệu, tránh bias, có kiểm chứng.
  - **(B) Biểu đồ & truyền đạt (30 điểm):** trung thực dữ liệu, không “bịa 0”, hiển thị context (kỳ đo, coverage, n).

**Quy tắc “khắt khe theo học thuật”:**
- Nếu **QA critical FAIL** (ví dụ liquidity semantics) → trụ cột (A) bị trừ mạnh vì mọi kết luận downstream có thể sai nghĩa.
- Mọi metric phải có **định nghĩa + unit + điều kiện hợp lệ**; thiếu cái nào sẽ bị trừ điểm dù code chạy được.
- Biểu đồ không được “mượt” bằng cách nối qua gap hay ép missing → 0.

---

## 3) Bảng điểm chi tiết

### (A) Hàm tính toán & phương pháp nghiên cứu — 64/70

| Hạng mục | Điểm tối đa | Điểm | Nhận xét học thuật (ngắn) | Bằng chứng/điểm tựa |
|---|---:|---:|---|---|
| A1. Data contract, unit, sign conventions | 10 | 8 | Có `data_contract` và safe ops; đã sửa cho phép giá trị âm. Bổ sung `get_value_magnitude()` để xử lý **sign convention** (revenue/COGS/expenses có thể âm) theo hướng research-grade và áp dụng ở các layer tính toán chính. Thanh khoản có lớp “normalize semantics” bằng cách **derive** nợ ngắn hạn từ totals khi `liabilities_current` không tin cậy. | `webapp/analysis/data_contract.py`, `webapp/analysis/metric_calculator.py`, `webapp/analysis/reconciliation.py` |
| A2. Period semantics & deterministic annual selection | 15 | 15 | Annual selector đã là **single source of truth** cho statement tables và đã gắn **provenance/audit** (candidate_count, selected_row_id, selection_reason, fallback_used) lên API/UI để tránh period-mismatch “âm thầm”. | `webapp/analysis/annual_selector.py`, `webapp/db.py`, `webapp/app.py` |
| A3. Metric definitions & source policy enforcement | 10 | 7 | Đã chuyển liquidity ratios sang **provided-first** theo data limits; thêm guardrails để không compute các outlier >20x từ statement `liabilities_current`. Vẫn cần “policy bắt buộc” xuyên suốt các module. | `webapp/analysis/metric_source_policy.yml`, `webapp/analysis/reconciliation.py` |
| A4. Statistical methods (percentile, risk metrics, log returns) | 10 | 10 | Có risk engine (log returns, VaR/ES/beta) + **IC/IR/t‑stat**, active vs benchmark (alpha/beta/IR), regime/stress summaries. Đã bổ sung **robust stats** cho signal (winsorize/MAD‑clip) và **robust portfolio aggregation** (median/trimmed mean) để kiểm soát outlier. *Vẫn thiếu bootstrap/inference “chuẩn paper” nhưng đã đạt mức research‑grade ứng dụng.* | `webapp/analysis/risk_analysis.py`, `webapp/analysis/backtest_factor_library.py` |
| A5. Robustness dưới giới hạn dữ liệu (PENDING/coverage) | 10 | 10 | Đã có bộ **robustness/sensitivity suite**: sweep `formation_lag_years`, ADTV, robust method, aggregation, TC, industry cap; kèm LOYO/rolling windows để kiểm tra độ bền theo thời gian. | `scripts/cli/run_robustness_suite.py`, `outputs/robustness_suite_quality_value_2021_2025.md` |
| A6. Validation: tests + QA tooling + reconciliation | 10 | 9 | Có unit tests cho return engine, factor backtest và các hàm robustness/selection; test suite pass end‑to‑end. QA vẫn WARN do data limits (raw liquidity semantics). | `webapp/analysis/test_return_engine.py`, `webapp/analysis/test_backtest_factor_library.py`, `pytest -q` |
| A7. Research design cho đầu tư (backtest, bias controls, IC/IR) | 5 | 5 | Đã có **factor library backtest (P2)**: cash‑dividend total return, investability filters (liquidity/staleness), transaction costs (turnover), IC/IR + attribution theo ngành & regime + stress summaries. Corporate actions beyond cash dividends và survivorship vẫn là data limits (được công bố). | `webapp/analysis/backtest_factor_library.py`, `scripts/cli/backtest_factor_library.py`, `outputs/backtest_factor_library_2021_2025.json` |

**Subtotal (A): 64/70**

---

### (B) Biểu đồ & truyền đạt thông tin — 28/30

| Hạng mục | Điểm tối đa | Điểm | Nhận xét học thuật (ngắn) | Bằng chứng/điểm tựa |
|---|---:|---:|---|---|
| B1. Trung thực missing data (không ép null→0, không nối qua gap) | 10 | 9 | Trend charts đã `spanGaps:false`, giữ null; đã sửa nhiều chỗ “truthy” làm mất dữ liệu 0 (bao gồm statement tables hiển thị 0). DuPont/CCC đã loại bỏ default missing → 0 trong phần tính/hiển thị (chỉ compute khi đủ thành phần). | `webapp/static/js/app.js` |
| B2. Annotation: unit, as-of period, n/coverage | 8 | 8 | Trend charts + audit card đã có FY range/n/coverage. Bổ sung thêm meta cho **scatter/radar/heatmap** (peer_count, excluded, missing) để diễn giải đúng dưới data limits. | `webapp/static/js/app.js`, `webapp/templates/index.html`, `webapp/app.py` |
| B3. So sánh ngành/peer: uncertainty & validity filtering | 6 | 6 | Đã bổ sung phân phối peer (histogram) + validity rules cho P/E (EPS>0), P/B (BVPS>0); benchmark/meta hiển thị excluded + lý do; domain histogram được trim theo P5–P95 để tránh outlier “nuốt” biểu đồ. | `webapp/app.py`, `webapp/static/js/app.js` |
| B4. Accessibility/UX phục vụ phân tích | 4 | 3 | UI có cải thiện ARIA, tooltip, chart sizing fixed. Thiếu export/download; audit panel cho selected annual row đã được bổ sung nhưng chưa phủ cho mọi chart/modal. | `webapp/static/js/app.js` |
| B5. Interpretation safeguards (không overclaim) | 2 | 2 | Research viz hiển thị rõ coverage/n và loại bỏ invalid; endpoint scatter áp dụng validity rules và meta excluded. Vẫn cần tiếp tục “status contract” cho toàn bộ scorecards. | `webapp/app.py`, `webapp/static/js/app.js` |

**Subtotal (B): 28/30**

---

## 4) “Bài toán nâng điểm” (roadmap tăng học thuật)

### P0 — Nâng điểm nhanh (ước tính +8 → +12 điểm)

1) **Rebuild DB sau khi fix mapping updater** (đặc biệt liabilities) → giảm/loại `liquidity_extremes` FAIL. *(PENDING)*  
   - Kỳ vọng: +6 đến +8 điểm (A1, A3, A6).
2) **Chuyển liquidity metrics sang “provided-first” + guardrail outlier**. *(DONE ở code; DB vẫn cần rebuild để QA PASS)*  
   - Đã triển khai: `metric_source_policy.yml`, guardrails trong `reconciliation` và module ngành.
3) **Hiển thị coverage/n/peer_count ngay trên chart**. *(DONE cho trend charts 5 năm)*  
   - Đã triển khai: subtitle meta dưới chart ROE/Net Margin.
4) **Period provenance/audit cho annual selection** (candidate_count, selected_row_id, selection_reason, fallback_used) + UI audit card. *(DONE)*  
   - Đã triển khai: `webapp/analysis/annual_selector.py`, `webapp/app.py`, `webapp/static/js/app.js`.
5) **Offline repair DB (liquidity semantics)**: derive `liabilities_current = liabilities_total - liabilities_non_current` khi raw outlier/missing. *(DONE)*  
   - Đã triển khai: `scripts/cli/repair_balance_sheet_liquidity.py` (tạo DB copy, không sửa in-place).

### P1 — Lên research-grade nội bộ (ước tính +12 → +20 điểm)

1) **Backtest harness** cho các signal chính (Piotroski, quality, value percentiles, low-vol) với walk-forward split, tránh look-ahead.  
2) **Robust statistics**: winsorize/MAD outlier + stability/sensitivity tests. *(DONE)*  
3) **Uncertainty & explainability**: criteria_available, provenance (selected annual row id), selection reason.

### P2 — Lên mức “ứng dụng đầu tư có kiểm chứng” (ước tính +15 → +25 điểm)

1) Total return (cash dividends) + thanh khoản/price staleness + transaction costs. *(DONE; corporate actions beyond cash dividends vẫn là data limits)*  
2) Factor library + IC/IR, attribution theo ngành & regime + stress summaries. *(DONE)*  
3) Stress testing & scenario analysis cho VN (lãi suất, tỷ giá, chu kỳ BĐS, hàng hoá…). *(PENDING – cần thêm macro data/series)*

---

## 5) Điểm tựa để audit (file/artefacts)

- Review tổng thể: `ACADEMIC_REVIEW_OVERALL.md`
- QA report chạy thực tế DB: `outputs/qa_report_2026-02-18.txt`
- Deterministic annual selection: `webapp/analysis/annual_selector.py`
- Data contract: `webapp/analysis/data_contract.py`
- Risk engine (VaR/ES/beta/log returns): `webapp/analysis/risk_analysis.py`
- UI charts & missing-data handling: `webapp/static/js/app.js`
- Updater mapping guardrails: `stock_database/financial_reports_updater.py`
