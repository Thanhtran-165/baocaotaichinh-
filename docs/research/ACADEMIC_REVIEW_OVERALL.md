# Review tổng thể dự án (góc độ học thuật) — 2026-02-18

## 0) Phạm vi & tiêu chí đánh giá

Mục tiêu của review này là đánh giá **tính học thuật** và **tính ứng dụng đầu tư** dưới **giới hạn dữ liệu hiện có**, theo 2 trục:

1) **Hàm tính toán & phương pháp nghiên cứu**  
   - Tính đúng đắn toán học (đơn vị, dấu, điều kiện hợp lệ, xử lý thiếu dữ liệu)  
   - Tính tái lập (deterministic), tránh “period-mismatch”, tránh look-ahead bias  
   - Tính kiểm chứng (có data contract, có QA check, có kiểm thử/đối soát)

2) **Biểu đồ / truyền đạt thông tin**  
   - Không “bịa dữ liệu” (không biến thiếu dữ liệu thành 0, không nối đường qua gap)  
   - Có chú thích đơn vị, kỳ đo (FY vs Q), *as-of* date, sample size (n) khi cần  
   - Tránh diễn giải quá mức khi dữ liệu không đủ (status PENDING/ERROR)

## 1) Reality check: giới hạn dữ liệu (DB hiện tại)

Các số liệu dưới đây được kiểm tra trực tiếp trên `vietnam_stocks.db`:

- **Financial ratios**: `financial_ratios` = **73,353** dòng; năm **2005–2025** (annual `quarter IS NULL` = **19,470** dòng).  
  - ROE annual non-null ≈ **99.959%**  
  - **beta annual non-null = 0.0%** → beta trong bảng ratios hiện *không dùng được*.
  - `quarter=5` tồn tại **31** dòng (không có coverage đủ tốt; nên bỏ qua về mặt học thuật).

- **Statement tables** (income/balance/cashflow): ~**177k** dòng mỗi bảng.  
  - Annual rows (`quarter IS NULL`) **bị trùng nặng**: số nhóm (symbol,year) annual = **19,761** nhưng nhóm bị trùng >1 dòng ~**14,06x** (≈ **71%**).  
  - Max số dòng trong 1 nhóm annual: income/balance **13**, cashflow **17**.
  - Kết luận: **Không thể** lấy “annual statement” bằng `WHERE quarter IS NULL LIMIT 1` nếu muốn tiêu chuẩn học thuật.

- **Price history**: `stock_price_history` = **4,872,768** dòng; date range toàn DB: **2004-08-18 → 2026-02-13**; số mã có giá = **1,715**.
  - `VNINDEX` có **2,082** dòng; date range: **2017-08-24 → 2025-12-23** (beta/risk theo VNINDEX sau mốc này sẽ thiếu).

## 2) Review học thuật (hàm tính toán & phương pháp)

### 2.1 Hợp đồng dữ liệu (Data Contract) & xử lý dấu (sign)

**Tình trạng tốt:**
- Pipeline đã có lớp `data_contract.py` để chuẩn hóa alias, unit, và các hàm `safe_*`.

**Issue quan trọng đã được sửa:**
- `safe_divide()` trước đây “khắt khe sai chỗ”: **cấm tử/mẫu âm** → làm hỏng nhiều chỉ số tài chính thực tế (lợi nhuận âm, vốn CSH âm…).  
  - Fix ở: `webapp/analysis/data_contract.py`
- Chuẩn hoá “sign convention” theo hướng research‑grade:
  - Thêm `get_value_magnitude()` cho các flow metrics (revenue/COGS/expenses) để xử lý trường hợp credit items bị lưu dấu âm.
  - Áp dụng vào các layer tính toán chính: `metric_calculator.py`, `reconciliation.py`, `core_analysis.py` (gross margin, asset turnover…).
  - UI (Income Statement) hiển thị **trị tuyệt đối** cho doanh thu/chi phí và có ghi chú để tránh diễn giải sai.

**Khuyến nghị (để nâng lên research-grade):**
- Chuẩn hóa “validity rules” theo metric (ví dụ: P/E chỉ có nghĩa khi EPS > 0; D/E chỉ có nghĩa khi equity > 0; current ratio chỉ có nghĩa khi current liabilities là tổng đúng nghĩa).
- Với metric có thể âm (margin, ROE/ROA), nên phân loại rõ: âm = “xấu/đặc biệt”, không coi là “invalid”.

### 2.2 Semantics kỳ báo cáo: annual selection phải deterministic

**Vấn đề học thuật gốc:** statement tables có nhiều dòng annual (quarter NULL) cho cùng (symbol,year).  
Nếu hệ thống chọn ngẫu nhiên/không nhất quán → **period-mismatch** lan sang Piotroski, Altman, CAGR, DuPont, định giá…

**Cải tiến đã triển khai:**
- Tạo **single source of truth** cho annual row selection: `webapp/analysis/annual_selector.py`
  - Income annual: chọn candidate có |net_revenue| lớn nhất (fallback revenue)
  - Balance annual: tối ưu theo anchor từ ratios (D/E, current ratio có guardrail), có penalty identity
  - Cashflow annual: gắn với balance sheet / CFO heuristic
- Buộc API/UI dùng annual selector thay vì “lấy đại 1 dòng annual”:
  - `webapp/db.py` (get_latest_row, get_metric_series yearly)
  - `webapp/app.py` (api_analysis dùng selector cho statements)

**Cải tiến bổ sung đã triển khai (P0):**
- Gắn provenance cho annual selection (statement tables): `selected_row_id`, `candidate_count`, `candidate_source`, `selection_reason`, `fallback_used` (API + UI audit card).
- `as_of_period` đã được gắn trong các endpoint annual (FY yyyy).

**Khuyến nghị tiếp theo (P0/P1):**
- Với yearly series dùng statement tables: thêm provenance theo từng điểm (ví dụ `selected_row_id`/`selection_reason`) để audit chart multi‑year.
- Nếu có thể thay đổi schema: thêm một cột marker “FY confirmed” hoặc lưu raw statement id từ nguồn.

### 2.3 Mapping & data semantics (điểm nghẽn học thuật)

**Vấn đề:** mapping từ API → DB có thể “đè” tổng bằng các dòng thành phần (đặc biệt `liabilities_current`).  
Hệ quả: current ratio tính từ BS có thể **nổ** (50x+), kéo sai annual row selection và mọi phân tích thanh khoản.

**Fix đã triển khai (giảm rủi ro trong các lần update tiếp theo):**
- `stock_database/financial_reports_updater.py`
  - Bỏ mapping các **sub-component liabilities** vào cột tổng `liabilities_current/liabilities_non_current`
  - Thêm **collision rule**: giữ **giá trị non-null đầu tiên** theo thứ tự mapping; chỉ fill khi đang None (kèm log debug).
- `webapp/tools/data_qa_checks.py`
  - Thêm check `liquidity_extremes`: flag các annual rows có `asset_current/liabilities_current > 20x` (thường là mapping/semantic issue).
- `webapp/analysis/reconciliation.py` + các module ngành đang chạy thực tế
  - Guardrail: nếu liquidity ratio computed từ statement là **outlier > 20x** → trả `None` và gắn cờ `INVALID` (tránh hiển thị kết luận sai).
  - Module ngành (BĐS/Bán lẻ/Hàng không) tránh tính Working Capital/Cash‑to‑ST‑Debt khi dữ liệu thanh khoản bị outlier.

**Khuyến nghị (P0/P1):**
- Với liquidity metrics, trong giai đoạn “data chưa sạch”, ưu tiên `financial_ratios.current_ratio/quick_ratio` (provided) thay vì computed từ BS.
- Viết “reconciliation gate”: nếu mismatch quá lớn giữa ratio table và computed, đánh dấu metric `UNRELIABLE` thay vì hiển thị như chắc chắn.

### 2.4 TTM / quarterly-based research (trong giới hạn dữ liệu)

Điểm mạnh: dự án đã có hướng đi đúng khi thêm **TTM** và cơ chế **status PENDING** để tránh diễn giải khi không đủ dữ liệu quý.

Khuyến nghị nâng học thuật:
- TTM phải yêu cầu **4 quý liên tiếp** (consecutive coverage) và công bố rõ coverage trong API/UI.
- YoY quý cần chú ý base effect + seasonality; nên có tuỳ chọn rolling 4Q.

### 2.5 Risk / price-based research (VaR, ES, beta…)

Điểm mạnh:
- `risk_analysis.py` dùng **log returns**, align theo ngày giao dịch chung khi tính beta (tốt về mặt học thuật).
- VaR/ES dùng percentile type-7 (đồng nhất với benchmark/percentile của dự án).

Giới hạn dữ liệu:
- `VNINDEX` chỉ có 2017-08-24 → 2025-12-23 nên beta sau đó có thể PENDING.
- Risk-free rate hiện là hằng số (mặc định 5%) → nên công bố rõ giả định và/hoặc cho phép cấu hình theo thời gian.

Khuyến nghị (P1/P2):
- Thêm “total return” (giá điều chỉnh cổ tức/CP thưởng) nếu có nguồn corporate actions, để Sharpe/Drawdown không bị lệch.
- Với VN: xử lý thanh khoản kém / phiên không giao dịch / giá đứng.

### 2.6 Đánh giá các module phân tích ngành (industry‑specific analysis)

Dự án đã phát triển các module phân tích chuyên sâu cho từng ngành. Tuy nhiên, **điểm học thuật quan trọng là “wiring thực tế” và “coverage dữ liệu”**:

- **Routing thực tế:** `webapp/analysis/industry_router.py` hiện **bật specialized analysis** cho: **Real estate, Manufacturing, Retail, Technology, Oil & gas, Aviation, Utilities**.  
  Riêng **Banking / Pharmaceutical / Insurance** hiện **fallback về core analysis** với ghi chú *“specialized_analysis_available = False”* do thiếu dữ liệu đặc thù/không khớp schema.

**Điểm mạnh:**
- **Real estate (`realestate_analysis.py`)**: Có bộ chỉ số đặc thù (inventory/assets, debt/equity, interest coverage, cash/short‑term debt…) và phần diễn giải strengths/risks/recommendations.
- **Manufacturing (`manufacturing_analysis.py`)**: Tập trung vào margin/turnover/working capital (CCC) và phân rã hiệu quả.
- **Retail (`retail_analysis.py`)**: Đúng hướng khi nhấn mạnh vòng quay tồn kho, margin, working capital (trong giới hạn dữ liệu).
- **Technology (`technology_analysis.py`)**: Khung phân tích hợp lý cho doanh nghiệp công nghệ (biên lợi nhuận, hiệu quả tài sản, tăng trưởng).
- **Aviation (`aviation_analysis.py`)**: Có các **proxy** aviation-specific (ví dụ “load factor proxy” theo `revenue/fixed_assets`, “fuel cost ratio” theo `COGS/revenue`) – hợp lý khi thiếu dữ liệu vận hành (ASK/RPK…).
- **Oil & gas (`oilgas_analysis.py`)**: Tập trung vào EBITDA margin, debt/EBITDA, interest coverage, OCF quality – phù hợp với dữ liệu tài chính sẵn có.
- **Utilities (`utilities_analysis.py`)**: Có cấu trúc đánh giá ổn (đòn bẩy, dòng tiền, biên lợi nhuận), có cảnh báo/rating.
- **Banking / Pharmaceutical / Insurance**: **Có module** (`banking_analysis.py`, `pharmaceutical_analysis.py`, `insurance_analysis.py`) nhưng hiện **chưa nên coi là “in production”** vì router đang fallback; nhiều metric cần trường dữ liệu đặc thù (loans, deposits, R&D expenses chuẩn hoá…) hoặc schema “current/previous”.

**Nhận xét học thuật:**
- Khung tư duy “industry-specific” là đúng hướng, nhưng **chất lượng học thuật phụ thuộc mạnh vào coverage và semantics** (đặc biệt liquidity).
- Các module hiện chưa được “chuẩn hoá contract” thống nhất (nhiều module tự định nghĩa `_safe_get/_safe_divide`, đôi khi default=0). Về học thuật, **default=0 có thể biến “missing” thành “0”** và làm lệch score/khuyến nghị.

**Khuyến nghị cải thiện (P1):**
- Chuẩn hóa output schema của tất cả module để dễ tích hợp dashboard/backtest (ví dụ: `metrics`, `scores`, `strengths`, `risks`, `recommendations`, `coverage`).
- Chuẩn hoá “missing semantics”: ưu tiên trả `None` + status `PENDING/MISSING_INPUT` thay vì default 0.
- Thêm “industry‑specific validity rules” (ví dụ: NIM chỉ có nghĩa khi interest income > 0; inventory ratio chỉ có nghĩa khi inventory > 0).
- Nếu muốn bật Banking/Pharma/Insurance: cần **định nghĩa rõ data requirements** và/hoặc pipeline tạo các trường proxy đáng tin (không tự động suy ra từ 0).

## 3) Review học thuật (biểu đồ & truyền đạt thông tin)

### 3.1 Nguyên tắc bắt buộc (dưới data limits)

- **Không convert thiếu dữ liệu → 0** (0 là thông tin, thiếu dữ liệu là thiếu dữ liệu).  
- **Không nối đường qua gap** (`spanGaps: false` cho line chart).  
- Tooltip phải nói rõ khi điểm dữ liệu bị thiếu.  
- Nếu metric phụ thuộc giả định (ví dụ risk-free rate), UI phải có note ngắn.

### 3.2 Các fix đã làm để tránh “misleading charts”

- `webapp/static/js/app.js`
  - Chuẩn hóa check missing bằng `isMissing()` (null/undefined).
  - Sửa các chỗ trước đây dùng điều kiện “truthy” làm **0 bị coi là N/A**:
    - benchmark median theo năm (`?? null`)
    - dividend yield history (`item.yield`)
    - percentile cutoffs (P5/P25/…)
    - PEG details (growth rate = 0 vẫn hiển thị)
    - statement tables (BCTC) hiển thị đúng giá trị **0** thay vì dấu “-”
  - Percentile chart: xử lý robust khi thiếu một phần cutoffs.
  - Trend charts 5 năm: hiển thị **FY range + n/coverage + missing + peer_count (FY latest)** ngay dưới tiêu đề chart (giúp diễn giải đúng trong data limits).
  - Thêm “Nguồn & Kỳ dữ liệu (Audit)” card để hiển thị provenance của annual selector (candidate_count, selected_row_id, selection_reason, fallback).

Khuyến nghị tiếp theo (P1):
- Trên mọi chart nên hiển thị: `as_of_period`, `n` (số điểm), và “data coverage” khi có gap.
- Với benchmark ngành: nên hiển thị `peer_count` theo từng metric (vì filtering theo validity rules).

### 3.3 Visualization nâng cao (research‑grade)

**Điểm mạnh hiện tại:**
- Trend chart có industry benchmark (trung vị ngành) và baseline 0%, hỗ trợ array benchmark per‑year.
- Tooltip giải thích chi tiết, ARIA labels cho accessibility.
- Gauge (Altman Z‑score, risk), progress bar (Piotroski F‑score), percentile ranking.
- Color coding nhất quán (xanh/vàng/đỏ) theo ngữ cảnh học thuật.
- CSS design system hỗ trợ responsive và dark/light theme.

**Đã triển khai (P2):**
- **Scatter plot (Peers)**: valuation vs quality theo ngành, có peer_count_valid/peer_count_raw và excluded (validity rules).  
  - API: `/api/research/peers/scatter/{symbol}` (`webapp/app.py`)  
  - UI: Tab Advanced → Research Visualizations (`webapp/templates/index.html`, `webapp/static/js/app.js`)
- **Heatmap correlation**: correlation matrix theo time series của công ty, hiển thị pairwise n và giữ missing là “-” (không ép 0). (`webapp/static/js/app.js`)
- **Radar chart**: company vs industry percentiles (đã invert các metric “lower is better” để trực quan hơn). (`webapp/static/js/app.js`)

**Còn thiếu (P2 tiếp theo):**
- Scatter plot: trend line + confidence interval (cần regression + cảnh báo sample size).
- **Waterfall chart** chi tiết hơn cho DuPont decomposition (ROE = Net margin × Asset turnover × Equity multiplier).
- **Interactive time‑series brush/zoom** để khám phá các giai đoạn biến động.

**Lưu ý:** Các visualization nâng cao cần được thiết kế với “data coverage” rõ ràng, tránh diễn giải quá mức khi dữ liệu ít.

## 4) Danh sách hành động (ưu tiên cho “research & đầu tư”)

### P0 (nên làm ngay)
- Rebuild/reload data sau khi fix mapping updater (để xoá hệ quả `liabilities_current` sai).
- Bắt buộc mọi endpoint/yearly series của statement tables phải qua annual selector (DONE; đã fix cả endpoint series yearly).
- Chốt “source of truth” cho liquidity metrics trong giai đoạn data chưa sạch (provided ratios vs computed).
- Tạm thời **không sử dụng liquidity computed từ balance sheet** nếu QA còn FAIL; ưu tiên hiển thị từ `financial_ratios` và gắn cờ `UNRELIABLE` khi mismatch lớn.
- Chạy QA report định kỳ: `python3 webapp/tools/data_qa_checks.py vietnam_stocks.db outputs/qa_report.txt`.

### P1 (nâng lên research-grade)
- Backtest harness (walk-forward) cho “signals” theo financial_ratios + price closes: tránh look-ahead bằng `signal_year = hold_year - 1`.  
  - Đã nâng lên P2: factor library + cash‑dividend total return + investability filters + transaction costs + IC/IR/regime/industry attribution (`webapp/analysis/backtest_factor_library.py`, `scripts/cli/backtest_factor_library.py`).
- Thêm ghi nhận uncertainty/coverage cho mọi score (criteria_available, sample size).
- Chuẩn hóa unit & naming trong UI (tỷ vs VND raw; decimal vs %).
- Chuẩn hóa output schema cho toàn bộ module phân tích ngành (cùng cấu trúc `key_metrics`, `scores`, `strengths`, `risks`, `recommendations`) để dùng được cho dashboard & backtest.
- Thực thi `metric_source_policy.yml` như “policy bắt buộc” ở layer phân tích (đặc biệt nhóm liquidity/leverage) và công bố rõ `source`/`inputs_used` cho các metric nhạy cảm.
- Chuẩn bị dữ liệu/endpoint phục vụ visualization nâng cao: correlation matrix, peer distribution theo năm, và “coverage metadata” (n, missing years).

### P2 (nâng lên ứng dụng đầu tư có kiểm chứng)
- Xây “factor library” (quality, value, momentum, low-vol) có IC/IR + active vs benchmark + stress summaries. *(DONE)*
- Thêm cash‑dividend total return + liquidity/staleness guardrails + transaction costs (turnover). *(DONE; corporate actions beyond cash dividends vẫn là data limits)*
- Survivorship-bias guard: giảm IPO/staleness bias bằng start/end gap filters; delisted coverage vẫn cần dữ liệu DB đáng tin hơn. *(PARTIAL)*
- Robust statistics + sensitivity (winsorize/MAD clip, LOYO/rolling windows, parameter sweeps) *(DONE; `scripts/cli/run_robustness_suite.py`, `outputs/robustness_suite_quality_value_2021_2025.md`)*
- Scenario macro (lãi suất/tỷ giá/hàng hoá…) *(PENDING – cần thêm macro series)*

---

## Phụ lục: file tham chiếu chính

- Data & methodology:
  - `webapp/analysis/METHODOLOGY.md`
  - `webapp/analysis/ACADEMIC_REVIEW_QUARTERLY_PRICE.md`
  - `webapp/analysis/VISUALIZATION_CHECKLIST.md`
- Core implementations:
  - `webapp/analysis/annual_selector.py`
  - `webapp/analysis/data_contract.py`
  - `webapp/analysis/return_engine.py`
  - `webapp/analysis/backtest_factor_library.py`
  - `scripts/cli/backtest_factor_library.py`
  - `webapp/db.py`
  - `webapp/app.py`
  - `webapp/templates/index.html`
  - `webapp/static/js/app.js`
  - `stock_database/financial_reports_updater.py`
  - `webapp/tools/data_qa_checks.py`
