# Financial Analysis Engine v2.1 - Methodology White Paper

## Abstract

Financial Analysis Engine (FAE) v2.1 là hệ thống phân tích tài chính chuyên sâu được thiết kế cho thị trường chứng khoán Việt Nam. Hệ thống kết hợp các phương pháp phân tích tài chính kinh điển với sự điều chỉnh phù hợp cho đặc thù thị trường mới nổi.

**Từ khóa:** Phân tích tài chính, Piotroski F-Score, Altman Z-Score, Risk Analysis, Phân tích ngành, Việt Nam

---

## 1. Giới thiệu

### 1.1 Bối cảnh

Thị trường chứng khoán Việt Nam có những đặc thù khác biệt so với các thị trường phát triển:
- Tỷ lệ sở hữu nội địa cao (>90%)
- Thanh khoản tập trung vào nhóm cổ phiếu đầu ngành
- Chế độ báo cáo tài chính theo VAS (Vietnamese Accounting Standards)
- Đòn bẩy tài chính cao hơn trung bình khu vực

### 1.2 Mục tiêu

FAE v2.0 được xây dựng với các mục tiêu:
1. Cung cấp phân tích tài chính có cơ sở học thuật vững chắc
2. Điều chỉnh phương pháp quốc tế cho phù hợp thị trường Việt Nam
3. Phân tích chuyên sâu theo đặc thù từng ngành

---

## 2. Cơ Sở Lý Thuyết

### 2.1 Phân Tích Rủi Ro (Risk Analysis)

#### 2.1.1 Volatility (Độ Biến Động)

**Nguồn:** Markowitz, H. (1952). "Portfolio Selection." *The Journal of Finance*, 7(1), 77-91.

**Công thức:**
```
σ_daily = sqrt(Σ(r_i - r̄)² / (n-1))
σ_annual = σ_daily × sqrt(252)
```

Trong đó:
- `r_i` = Log return ngày thứ i: ln(P_t / P_{t-1})
- `r̄` = Trung bình log return
- `n` = Số ngày giao dịch
- `252` = Số ngày giao dịch trong năm (NYSE convention cho Việt Nam)

**Các kỳ đo lường:**
- 30-day volatility: Độ biến động ngắn hạn
- 90-day volatility: Độ biến động trung hạn
- 1-year volatility: Độ biến động dài hạn (annualized)

**Rating (dựa trên annualized volatility):**
| Volatility | Rating | Mô tả |
|------------|--------|-------|
| < 20% | Thấp | Biến động thấp, ổn định |
| 20-35% | Trung bình | Biến động vừa phải |
| 35-50% | Cao | Biến động cao |
| > 50% | Rất cao | Rủi ro biến động rất cao |

**Giới hạn:**
- Giả định returns tuân theo phân phối chuẩn (thực tế thường có fat tails)
- Không phản ánh jump risk (sự kiện bất ngờ)
- Historical volatility có thể không dự báo được future volatility

#### 2.1.2 Beta (Hệ Số Beta)

**Nguồn:** Sharpe, W. F. (1964). "Capital Asset Prices: A Theory of Market Equilibrium under Conditions of Risk." *The Journal of Finance*, 19(3), 425-442.

**Công thức:**
```
β = Cov(Stock, Market) / Var(Market)
```

Trong đó:
- `Cov(Stock, Market)` = Hiệp phương sai giữa return cổ phiếu và return thị trường (VNINDEX)
- `Var(Market)` = Phương sai return thị trường

**Đối chiếu:**
- Market index: VNINDEX (VN-Index)
- Yêu cầu tối thiểu: 10 ngày giao dịch

**Rating:**
| Beta | Rating | Diễn giải |
|------|--------|-----------|
| < 0 | Phản hướng | Di chuyển ngược thị trường |
| 0-0.5 | Phòng thủ | Ít biến động hơn thị trường |
| 0.5-1.0 | Trung bình | Biến động thấp hơn thị trường |
| 1.0-1.5 | Aggressive | Biến động mạnh hơn thị trường |
| > 1.5 | Rủi ro cao | Biến động rất mạnh |

**Giới hạn:**
- Beta thay đổi theo thời gian (non-stationary)
- Không phản ánh downside risk riêng lẻ
- Phụ thuộc vào kỳ đo lường (time horizon bias)

#### 2.1.3 VaR (Value at Risk)

**Nguồn:** Jorion, P. (2007). *Value at Risk: The New Benchmark for Managing Financial Risk*. McGraw-Hill.

**Công thức (Historical Method):**
```
VaR_α = -Percentile(Returns, 1-α)
```

Trong đó:
- `α` = Mức tin cậy (95% hoặc 99%)
- `Percentile` = Phân vị thứ (1-α) của return distribution

**Kỳ đo lường:**
- VaR 95%: Mức lỗ tối đa với 95% độ tin cậy trong 1 ngày
- VaR 99%: Mức lỗ tối đa với 99% độ tin cậy trong 1 ngày

**Rating (dựa trên VaR 95%):**
| VaR 95% | Rating | Mô tả |
|---------|--------|-------|
| < 3% | Thấp | Rủi ro hàng ngày thấp |
| 3-5% | Trung bình | Rủi ro hàng ngày vừa phải |
| 5-8% | Cao | Rủi ro hàng ngày cao |
| > 8% | Rất cao | Rủi ro hàng ngày rất cao |

**Giới hạn:**
- Historical VaR giả định lịch sử lặp lại (past ≠ future)
- Không đo lường được tail risk (beyond VaR)
- Cần kết hợp với Expected Shortfall (ES) để đánh giá tail risk

#### 2.1.4 Expected Shortfall (ES/CVaR)

**Nguồn:** Acerbi, C., & Tasche, D. (2002). "On the Coherence of Expected Shortfall." *Journal of Banking & Finance*, 26(7), 1487–1503.

**Khái niệm:**
Expected Shortfall (ES), còn gọi là Conditional VaR (CVaR), đo lường **kỳ vọng mức lỗ** trong vùng tail (tức là khi đã vượt ngưỡng VaR).

**Công thức (Historical Method):**
```
ES_α = E[-R | R ≤ Q_{1-α}(R)]
```

Trong đó:
- `α` = mức tin cậy (95% hoặc 99%)
- `Q_{1-α}` = phân vị (1-α) của phân phối returns

**Giới hạn:**
- Nhạy với số quan sát (cần đủ dài để tail ổn định)
- Phụ thuộc mạnh vào điều kiện thị trường trong mẫu (regime dependence)

#### 2.1.5 Sharpe Ratio

**Nguồn:** Sharpe, W. F. (1966). "Mutual Fund Performance." *The Journal of Business*, 39(1), 119-138.

**Công thức:**
```
Sharpe = (R - R_f) / σ
```

Trong đó:
- `R` = Return của cổ phiếu (annualized)
- `R_f` = Risk-free rate (mặc định 5% cho Việt Nam)
- `σ` = Volatility (annualized)

**Risk-free rate cho Việt Nam:**
- Mặc định: 5% năm (lãi suất trái phiếu chính phủ)
- Có thể điều chỉnh theo lãi suất thị trường

**Rating:**
| Sharpe Ratio | Rating | Diễn giải |
|--------------|--------|-----------|
| < 0 | Kém | Lợi nhuận thấp hơn lãi suất phi rủi ro |
| 0-0.5 | Yếu | Risk-adjusted return chưa hấp dẫn |
| 0.5-1.0 | Trung bình | Risk-adjusted return khá |
| 1.0-2.0 | Tốt | Risk-adjusted return cao |
| > 2.0 | Xuất sắc | Risk-adjusted return rất cao |

**Giới hạn:**
- Giả định returns tuân theo phân phối chuẩn
- Không phân biệt upside và downside volatility
- Sensitive to risk-free rate choice

#### 2.1.6 Sortino Ratio

**Nguồn:** Sortino, F. A., & Price, L. N. (1994). "Performance Measurement in a Downside Risk Framework." *The Journal of Investing*, 3(3), 59–64.

**Công thức:**
```
Sortino = (R - R_t) / σ_downside
```

Trong đó:
- `R_t` = target/minimum acceptable return (thường lấy 0% hoặc risk-free)
- `σ_downside` = downside deviation (chỉ xét phần returns dưới ngưỡng)

**Ý nghĩa:**
- Tách downside risk khỏi upside volatility (phù hợp khi returns lệch và có fat tails)

#### 2.1.7 Maximum Drawdown (MDD)

**Nguồn:** Magdon-Ismail, M., & Atiya, A. F. (2004). "Maximum Drawdown." *Risk Magazine*, 17(10), 99-102.

**Công thức:**
```
MDD = max[(Peak - Trough) / Peak]
```

Trong đó:
- `Peak` = Giá đỉnh trước khi giảm
- `Trough` = Giá đáy sau khi giảm từ đỉnh
- Tính toán trên toàn bộ lịch sử giá

**Rating:**
| MDD | Rating | Mô tả |
|-----|--------|-------|
| < 10% | Thấp | Drawdown nhỏ, phục hồi nhanh |
| 10-20% | Trung bình | Drawdown vừa phải |
| 20-35% | Cao | Drawdown lớn, phục hồi chậm |
| > 35% | Rất cao | Drawdown rất lớn, rủi ro cao |

**Giới hạn:**
- Không cho biết thời gian phục hồi (recovery time)
- Phụ thuộc vào thời gian quan sát (time period bias)
- Không phản ánh tần suất drawdown (drawdown frequency)

#### 2.1.8 Calmar Ratio

**Nguồn:** Young, T. W. (1991). *Calmar Ratio: A Smoother Measure of Risk-Adjusted Return* (industry usage; widely adopted in managed futures).

**Công thức:**
```
Calmar = Annualized Return / Maximum Drawdown
```

**Ý nghĩa:**
- Thực dụng cho nhà đầu tư dài hạn vì liên hệ trực tiếp lợi nhuận với tổn thất cực đại trong kỳ quan sát.

---

### 2.2 Phân Tích Cốt Lõi (Core Analysis)

#### 2.2.0 Kỳ báo cáo (Annual / Quarter / TTM)

Với dữ liệu báo cáo tài chính theo quý, hệ thống bổ sung lớp **chuẩn hoá kỳ (period semantics)** để tránh trộn lẫn số liệu không cùng kỳ:

- **Annual (FY):** số liệu cả năm (flow) và snapshot cuối năm (balance sheet).
- **Quarter:** số liệu riêng quý (flow) và snapshot cuối quý.
- **TTM (Trailing Twelve Months):** tổng 4 quý gần nhất cho các chỉ tiêu dạng flow:
  - `Revenue_TTM = Σ_{i=0..3} Revenue_{t-i}`
  - `NetProfit_TTM = Σ_{i=0..3} NetProfit_{t-i}`
  - Tăng trưởng TTM YoY: `TTM_t / TTM_{t-4} - 1`

**Lưu ý học thuật quan trọng:**
- Các chỉ số trong `financial_ratios` ở dòng quý có thể là **snapshot/TTM** (ví dụ P/E) trong khi `EPS` là **quarter-only**. Vì vậy, các so sánh/validity rules phải gắn nhãn kỳ và tránh kiểm tra P/E quý bằng EPS quý nếu không có EPS TTM chuẩn.

#### 2.2.1 Piotroski F-Score

**Nguồn:** Piotroski, J. D. (2000). "Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers." *Journal of Accounting Research*, 38, 1-41.

**Công thức:** Tổng 9 tiêu chí nhị phân (0 hoặc 1 điểm)

| Nhóm | Tiêu chí | Điểm |
|------|----------|------|
| **Profitability** | ROA > 0 | 1 |
| | OCF > 0 | 1 |
| | ROA năm nay > ROA năm trước | 1 |
| | OCF > Net Income | 1 |
| **Leverage** | Debt/Assets giảm | 1 |
| | Current Ratio tăng | 1 |
| | Không phát hành cổ phiếu mới | 1 |
| **Efficiency** | Gross Margin tăng | 1 |
| | Asset Turnover tăng | 1 |

**Điều chỉnh cho Việt Nam:**
- ROA threshold: 0% (thay vì dương) do khấu hao cao
- OCF/Net Income: Threshold 0.8 (thay vì > 1) do working capital

**Giới hạn phương pháp:**
- Thiếu tính đến chất lượng earnings
- Không phân biệt nguồn gốc cash flow
- Hiệu quả giảm trong thị trường hiệu quả

#### 2.2.2 Altman Z-Score

**Nguồn:** Altman, E. I. (1968). "Financial Ratios, Discriminant Analysis and the Prediction of Corporate Bankruptcy." *The Journal of Finance*, 23(4), 589-609.

**Công thức gốc:**
```
Z = 1.2×X₁ + 1.4×X₂ + 3.3×X₃ + 0.6×X₄ + 1.0×X₅

X₁ = Working Capital / Total Assets
X₂ = Retained Earnings / Total Assets
X₃ = EBIT / Total Assets
X₄ = Market Cap / Book Value of Debt
X₅ = Sales / Total Assets
```

**Điều chỉnh cho Việt Nam:**
- X₄: Sử dụng Market Cap / Total Liabilities (không có book value of debt)
- Hệ số điều chỉnh cho thị trường mới nổi:
  - Z' = 3.25 + 6.56×X₁ + 3.26×X₂ + 6.72×X₃ + 1.05×X₄

**Giới hạn phương pháp:**
- Mẫu nghiên cứu gốc là công ty Mỹ (1946-1965)
- Không áp dụng tốt cho công ty tài chính (ngân hàng, bảo hiểm)
- Cần recalibration cho từng thị trường

**Phân loại:**
| Z-Score | Phân loại | Mô tả |
|---------|-----------|-------|
| Z > 2.99 | Safe Zone | An toàn |
| 1.81 < Z < 2.99 | Grey Zone | Vùng xám |
| Z < 1.81 | Distress Zone | Nguy cơ |

#### 2.2.3 CAGR (Compound Annual Growth Rate)

**Công thức:**
```
CAGR = (V_end / V_start)^(1/n) - 1
```

**Ứng dụng:**
- Revenue CAGR (3-year, 5-year, 10-year)
- Net Profit CAGR
- Total Assets CAGR
- Equity CAGR

**Giới hạn:**
- Không phản ánh volatility trong kỳ
- Nhạy cảm với điểm bắt đầu và kết thúc

#### 2.2.4 Cash Flow Quality Score

**Mục tiêu:** Đánh giá chất lượng chuyển đổi từ lợi nhuận kế toán sang tiền mặt

**Thành phần:**
1. **OCF/Net Income** (40 điểm): Tỷ lệ dòng tiền hoạt động trên lợi nhuận
2. **FCF/Net Income** (30 điểm): Tỷ lệ dòng tiền tự do trên lợi nhuận
3. **OCF Consistency** (30 điểm): Số năm có OCF dương

**Công thức:**
```
OCF/NI = Operating Cash Flow / Net Income
FCF/NI = (OCF - |CapEx|) / Net Income
Consistency = (Số năm OCF > 0) / (Tổng số năm) × 30
Score = (OCF/NI score) + (FCF/NI score) + Consistency
```

**Rating:**
| Score | Rating | Diễn giải |
|-------|--------|-----------|
| ≥ 80 | Rất tốt | Dòng tiền mạnh, chuyển đổi tốt |
| 60-79 | Tốt | Dòng tiền khá |
| 40-59 | Trung bình | Dòng tiền trung bình |
| 20-39 | Yếu | Dòng tiền kém |
| < 20 | Rất yếu | Dòng tiền rất kém |

**Giới hạn:**
- CapEx âm (cash outflow) cần xử lý đặc biệt
- Không phân biệt CapEX duy trì vs mở rộng
- Cần ít nhất 2 năm dữ liệu

#### 2.2.5 Working Capital Efficiency

**Cash Conversion Cycle (CCC):**
```
CCC = DSO + DIO - DPO

DSO = (Accounts Receivable / Revenue) × 365
DIO = (Inventory / COGS) × 365
DPO = (Accounts Payable / COGS) × 365
```

**Rating:**
| CCC | Rating | Diễn giải |
|-----|--------|-----------|
| < 30 ngày | Xuất sắc | Vòng quay vốn nhanh |
| 30-60 ngày | Tốt | Vòng quay vốn tốt |
| 60-90 ngày | Trung bình | Vòng quay vốn trung bình |
| 90-120 ngày | Cần cải thiện | Vòng quay vốn chậm |
| > 120 ngày | Kém | Vòng quay vốn rất chậm |

**Giới hạn:**
- Phụ thuộc đặc thù ngành (retail: CCC thấp, manufacturing: CCC cao)
- 365 ngày giả định (không tính seasonal business)
- Không phản ánh terms of trade changes

#### 2.2.6 Overall Health Score

**Công thức:**
```
Health Score = 0.30×Profitability + 0.25×Efficiency + 0.25×Leverage + 0.20×Liquidity
```

**Thành phần:**

1. **Profitability Score** (30%):
   - ROE: ≥20% (40đ), 15-20% (32đ), 10-15% (24đ), 5-10% (16đ), <5% (8đ)
   - ROA: ≥10% (35đ), 7-10% (28đ), 5-7% (21đ), 3-5% (14đ), <3% (7đ)
   - Net Margin: ≥15% (25đ), 10-15% (20đ), 5-10% (15đ), 2-5% (10đ), <2% (5đ)

2. **Efficiency Score** (25%):
   - Asset Turnover: ≥1.5 (50đ), 1.2-1.5 (40đ), 1.0-1.2 (30đ), 0.8-1.0 (20đ), <0.8 (10đ)
   - Inventory Turnover: ≥10 (50đ), 7-10 (40đ), 5-7 (30đ), 3-5 (20đ), <3 (10đ)

3. **Leverage Score** (25%):
   - Debt/Equity: ≤0.5 (50đ), 0.5-1.0 (40đ), 1.0-1.5 (30đ), 1.5-2.0 (20đ), >2.0 (10đ)
   - Interest Coverage: ≥5 (50đ), 3-5 (40đ), 2-3 (30đ), 1.5-2 (20đ), <1.5 (10đ)

4. **Liquidity Score** (20%):
   - Current Ratio: ≥2.0 (50đ), 1.5-2.0 (40đ), 1.2-1.5 (30đ), 1.0-1.2 (20đ), <1.0 (10đ)
   - Quick Ratio: ≥1.5 (50đ), 1.2-1.5 (40đ), 1.0-1.2 (30đ), 0.8-1.0 (20đ), <0.8 (10đ)

**Rating:**
| Score | Rating | Diễn giải |
|-------|--------|-----------|
| ≥ 80 | Rất mạnh | Tài chính rất khỏe |
| 60-79 | Mạnh | Tài chính khỏe |
| 40-59 | Trung bình | Tài chính trung bình |
| 20-39 | Yếu | Tài chính yếu |
| < 20 | Rất yếu | Tài chính rất yếu |

---

### 2.3 Data Contract & Mapping

#### 2.3.1 Column Alias Mapping

**Mục tiêu:** Chuẩn hóa mapping giữa tên cột database và tên biến code

**Cấu trúc:**
```python
COLUMN_ALIASES = {
    "total_liabilities": ["liabilities_total"],  # DB → Code
    "current_liabilities": ["liabilities_current"],
    "total_equity": ["equity_total"],
    "operating_cash_flow": ["net_cash_from_operating_activities"],
    "capital_expenditure": ["purchase_purchase_fixed_assets"],
    # ... thêm mappings khác
}
```

**Lợi ích:**
- Tách biệt schema DB và logic code
- Dễ bảo trì khi DB schema thay đổi
- Hỗ trợ multiple column names cho cùng metric

#### 2.3.2 Unit Conventions

**Các loại unit:**
- `VND`: Giá trị tiền tệ gốc (raw amounts)
- `decimal`: Tỷ số (0.20 = 20%)
- `x`: Hệ số (1.5x, 2.0x)
- `days`: Số ngày

**Ví dụ:**
```python
UNIT_CONVENTIONS = {
    "revenue": "VND",
    "roe": "decimal",  # 0.20 = 20%
    "pe_ratio": "x",   # 10.0x
    "dso": "days",     # 45 days
}
```

#### 2.3.3 Safe Calculation Functions

**Mục tiêu:** Tránh lỗi khi tính toán với dữ liệu missing/invalid

**Hàm chính:**
```python
safe_divide(numerator, denominator, default=None)
safe_sum(*values)
safe_multiply(*values, default=None)
```

**Xử lý special cases:**
- Free Cash Flow: `FCF = OCF - |CapEx|` (CapEx thường âm trong DB)
- Working Capital: `WC = Current Assets - Current Liabilities`
- EBIT: Ưu tiên `operating_profit`, fallback `net_income + interest_expense + tax_expense`

---

### 2.4 Peer Benchmark & Percentile Analysis

#### 2.4.1 Percentile Calculation

**Nguồn:** Hyndman, R. J., & Fan, Y. (1996). "Sample Quantiles in Statistical Packages." *The American Statistician*, 50(4), 361-365.

**Phương pháp:** Linear interpolation type-7 (numpy default)

**Công thức:**
```python
def calculate_percentiles(values):
    """
    Calculate percentiles using linear interpolation (type-7 method).

    This matches numpy.percentile method for academic rigor.
    """
    sorted_values = sorted(values)
    n = len(sorted_values)

    def get_percentile(p):
        # Calculate index using linear interpolation
        index = (p / 100.0) * (n - 1)
        lower_index = int(index)
        upper_index = min(lower_index + 1, n - 1)
        fraction = index - lower_index

        # Linear interpolation between adjacent values
        if lower_index == upper_index:
            return sorted_values[lower_index]
        else:
            lower_value = sorted_values[lower_index]
            upper_value = sorted_values[upper_index]
            return lower_value + fraction * (upper_value - lower_value)

    return {
        "p5": get_percentile(5),
        "p25": get_percentile(25),  # Q1
        "p50": get_percentile(50),  # Median
        "p75": get_percentile(75),  # Q3
        "p95": get_percentile(95),
    }
```

**Ứng dụng:**
- Historical P/E percentiles (5-year)
- Historical P/B percentiles (5-year)
- Industry comparison metrics

#### 2.4.2 Peer Benchmark Methodology

**Dữ liệu peer:**
```sql
-- Get all peer values for a specific metric and year
SELECT f.price_to_earnings as value
FROM financial_ratios f
JOIN stock_industry s ON f.symbol = s.ticker
WHERE s.icb_name3 = ? AND f.year = ? AND f.quarter IS NULL
  AND f.price_to_earnings IS NOT NULL
```

**Tính toán benchmark:**
```python
# Calculate median using percentile method
peer_values = [row["value"] for row in cursor.fetchall()]
median_val = calculate_percentile(peer_values, 50)  # p50 = median
```

**Metrics returned:**
- `median`: Giá trị trung vị (median) của peer group (không phải AVG)
- `p25`: Phân vị 25 (Q1)
- `p75`: Phân vị 75 (Q3)
- `peer_count`: Số lượng công ty trong peer group

**Percentile rank calculation:**
```
Percentile Rank = (Số peer < company) / (Tổng số peer) × 100
```

**Rating:**
| Percentile Rank | Rating | Diễn giải |
|-----------------|--------|-----------|
| ≥ 75% | Top quartile | Top đầu ngành |
| 50-75% | Above average | Trên trung bình |
| 25-50% | Below average | Dưới trung bình |
| < 25% | Bottom quartile | Đáy ngành |

**Giới hạn:**
- Peer group definition có thể không chính xác (ICB classification issues)
- Small sample size cho niche industries
- Outliers có thể skew metrics

---

### 2.5 Phân Tích Ngành Chuyên Sâu (Industry Analysis)

#### 2.5.1 Ngân Hàng (Banking)

**Cơ sở lý thuyết:** Basel III Framework, FDIC Bank Failure Prediction Models

| Chỉ số | Công thức | Benchmark VN |
|--------|-----------|--------------|
| NIM | (Interest Income - Interest Expense) / Earning Assets | 2.5-3.5% |
| NPL | NPL / Total Loans | < 3% |
| CAR | Tier 1 + Tier 2 Capital / RWA | > 8% (Basel) |
| LDR | Loans / Deposits | 80-100% |
| Cost/Income | Operating Expenses / Operating Income | < 50% |

**Điều chỉnh cho Việt Nam:**
- NPL: Sử dụng LLR/Total Loans làm proxy nếu NPL không có
- CAR: Tính approximative từ Equity/Assets × 10

#### 2.5.2 Bất Động Sản (Real Estate)

**Cơ sở lý thuyết:** REIT Analysis Framework, Property Development Cycle

| Chỉ số | Ý nghĩa | Benchmark VN |
|--------|---------|--------------|
| Inventory/Assets | Tỷ lệ dự án đang phát triển | 40-70% (bình thường) |
| Debt/Equity | Đòn bẩy | 100-300% (chấp nhận cao) |
| Cash/ST Debt | Khả năng hoàn thành dự án | > 0.5 |
| Interest Coverage | Khả năng trả lãi | > 1.5 |

**Đặc thù Việt Nam:**
- Pre-sales model phổ biến → Negative working capital bình thường
- Land bank quan trọng nhưng khó định giá
- Project-based revenue recognition

#### 2.5.3 Sản Xuất (Manufacturing)

**Cơ sở lý thuyết:** DuPont Analysis Extension, Capacity Utilization Theory

| Chỉ số | Công thức | Benchmark |
|--------|-----------|-----------|
| Inventory Days | 365 × Inventory / COGS | 30-90 days |
| Fixed Asset Turnover | Revenue / Fixed Assets | > 1.0 |
| Gross Margin | (Revenue - COGS) / Revenue | Varies by industry |
| CapEx/Depreciation | CapEx / D&A | > 1 = expanding |

**Benchmarks theo ngành con:**
- Thép: Gross Margin 10-15%
- Xi măng: Gross Margin 20-30%
- Hóa chất: Gross Margin 15-25%

#### 2.5.4 Bán Lẻ (Retail)

**Cơ sở lý thuyết:** Retail Metrics Framework, Inventory Management Theory

| Chỉ số | Công thức | Benchmark VN |
|--------|-----------|--------------|
| Inventory Turnover | COGS / Average Inventory | > 6x |
| Same-Store Sales Growth | (Current Year Sales - Previous Year) / Previous Year | > 5% |
| Gross Margin | (Revenue - COGS) / Revenue | 20-35% |

**Đặc thù Việt Nam:**
- Modern trade vs traditional trade mix
- High competition → Low margin pressure
- E-commerce adoption impact

#### 2.5.5 Công Nghệ (Technology)

**Cơ sở lý thuyết:** Software Business Model, Tech Valuation Framework

| Chỉ số | Ý nghĩa | Benchmark VN |
|--------|---------|--------------|
| R&D/Sales | Chi phí R&D trên doanh thu | > 5% (software) |
| Gross Margin | Biên lợi nhuận gộp | > 50% (software) |
| Revenue Growth | Tăng trưởng doanh thu | > 20% |

**Đặc thù Việt Nam:**
- IT services dominance (vs product)
- Outsourcing model phổ biến
- Scalability challenges

#### 2.5.6 Dầu Khí (Oil & Gas)

**Cơ sở lý thuyết:** E&P Economics, Refining Margins

| Chỉ số | Công thức | Benchmark |
|--------|-----------|-----------|
| Reserve Replacement | Reserves Added / Production | > 100% |
| Finding Cost | Exploration Cost / Reserves Added | Varies |
| Operating Margin | Operating Profit / Revenue | > 20% |

**Đặc thù Việt Nam:**
- State-dominated sector
- PIMEX (Petrovietnam) influence
- Commodity price sensitivity

#### 2.5.7 Hàng Không (Aviation)

**Cơ sở lý thuyết:** Airline Economics, Transport Metrics

| Chỉ số | Công thức | Benchmark |
|--------|-----------|-----------|
| Load Factor | Revenue Passengers / Available Seats | > 80% |
| CASM | Cost per Available Seat Mile | Industry avg |
| RASK | Revenue per Available Seat Mile | > CASM |

**Đặc thù Việt Nam:**
- Growing market (high growth potential)
- Fuel price pass-through limited
- Airport infrastructure constraints

#### 2.5.8 Điện Lực (Utilities)

**Cơ sở lý thuyết:** Regulatory Economics, Power Generation

| Chỉ số | Ý nghĩa | Benchmark VN |
|--------|---------|--------------|
| Capacity Factor | Actual Output / Maximum Possible | > 70% |
| Revenue/Unit | Doanh thu trên kWh | Regulated |
| Debt/Equity | Đòn bẩy | < 2.0x |

**Đặc thù Việt Nam:**
- Regulated prices (EVN)
- Long-term power purchase agreements
- Renewable energy transition

#### 2.5.9 Ngành Chưa Có Phân Tích Chuyên Biệt (Disabled Industries)

**Ngành chưa sẵn sàng:**
1. **Ngân hàng (Banking)**
   - Lý do: Thiếu specialized metrics (NPL, LLR, CAR, LDR)
   - Fallback: Core analysis với note
   - Flag: `specialized_analysis_available = False`

2. **Bảo hiểm (Insurance)**
   - Lý do: Thiếu insurance-specific metrics (claims ratio, combined ratio)
   - Fallback: Core analysis với note
   - Flag: `specialized_analysis_available = False`

3. **Dược phẩm (Pharmaceutical)**
   - Lý do: Thiếu R&D data, pipeline analysis
   - Fallback: Core analysis với note
   - Flag: `specialized_analysis_available = False`

**Hành động:**
- Hiển thị phân tích tổng hợp (core analysis)
- Thông báo cho người biết về việc thiếu specialized metrics
- Thu thập dữ liệu và phát triển trong tương lai

---

## 3. Kiến Trúc Hệ Thống

### 3.1 Modular Design

```
webapp/analysis/
├── core_analysis.py          # Phase 0: Core methods
├── data_contract.py          # Data standardization & mapping
├── risk_analysis.py          # Phase 8: Risk metrics
├── valuation_analysis.py     # Peer benchmark & percentiles
├── realestate_analysis.py    # Phase 2: Real Estate
├── manufacturing_analysis.py # Phase 3: Manufacturing
├── retail_analysis.py        # Phase 4: Retail
├── technology_analysis.py    # Phase 5: Technology
├── oilgas_analysis.py        # Phase 6: Oil & Gas
├── aviation_analysis.py      # Phase 7: Aviation
├── utilities_analysis.py     # Phase 9: Utilities
├── pharmaceutical_analysis.py # Phase 8: Pharma (disabled)
├── banking_analysis.py       # Phase 1: Banks (disabled)
├── insurance_analysis.py     # Phase 10: Insurance (disabled)
└── industry_router.py        # Auto-routing
```

### 3.2 Industry Detection

Hệ thống sử dụng 2-tier matching:
1. **Ticker Override:** Danh sách 170+ ticker đã map sẵn với ngành
2. **ICB Name Matching:** Pattern matching với tên ngành ICB (bilingual support)

**Ngành được hỗ trợ (Active):**
- Real Estate (VIC, VHM, NLG, KDH, ...)
- Manufacturing Steel (HPG, HSG, NKG, ...)
- Manufacturing Cement (VNM, BTP, BCC, ...)
- Manufacturing Chemicals (DCM, DPM, BMP, ...)
- Retail (MWG, FRT, PNJ, DGW, ...)
- Technology (FPT, CMG, ELC, ...)
- Oil & Gas (GAS, PVD, PVS, ...)
- Aviation (VJC, HVN, BAF, ...)
- Utilities (POW, NT2, GEG, ...)

**Ngành chưa có specialized analysis (Disabled):**
- Banking (VCB, BID, CTG, ...) → Falls back to core analysis
- Insurance (BVH, BMI, BIC, ...) → Falls back to core analysis
- Pharmaceutical (DHG, IMP, DPG, ...) → Falls back to core analysis

**Indicator flag:**
- `specialized_analysis_available = True`: Active industry module
- `specialized_analysis_available = False`: Fallback to core analysis

---

## 4. Giới Hạn Phương Pháp

### 4.1 Giới Hạn Chung

1. **Dữ liệu:** Phụ thuộc vào chất lượng báo cáo tài chính
2. **Thời gian:** Dữ liệu lịch sử không đảm bảo kết quả tương lai
3. **Thị trường:** Điều chỉnh cho VN có thể không optimal
4. **Proxy:** Một số chỉ số sử dụng proxy do thiếu dữ liệu

### 4.2 Giới Hạn Cụ Thể

| Phương pháp | Giới hạn |
|-------------|----------|
| **Risk Metrics** | |
| Volatility | Giả định normal distribution, không phản ánh tail risk |
| Beta | Non-stationary, phụ thuộc time horizon |
| VaR | Historical method không dự báo được future tail events |
| Sharpe Ratio | Sensitive to risk-free rate, không phân biệt upside/downside risk |
| Max Drawdown | Không phản ánh recovery time, time period bias |
| **Core Analysis** | |
| Piotroski F-Score | Không tính market timing, thiếu earnings quality |
| Altman Z-Score | Không áp dụng cho ngân hàng, cần recalibration cho VN |
| CAGR | Không phản ánh volatility, nhạy cảm start/end points |
| Cash Flow Quality | Không phân biệt CapEx duy trì vs mở rộng |
| **Peer Benchmark** | |
| Percentile Analysis | Small sample size cho niche industries |
| Industry Averages | Outliers có thể skew metrics |
| ICB Classification | Có thể không chính xác cho một số công ty |
| **Industry Analysis** | |
| Banking | Thiếu specialized metrics (NPL, LLR, CAR, LDR) |
| Insurance | Thiếu insurance-specific metrics (claims ratio, combined ratio) |
| Pharmaceutical | Thiếu R&D data, pipeline analysis |

---

## 5. Hướng Phát Triển

### 5.1 Ngắn Hạn

- [ ] Backtest hiệu quả dự báo của các chỉ số
- [ ] Recalibrate Altman Z-Score cho Việt Nam
- [ ] Thêm dữ liệu R&D từ nguồn khác

### 5.2 Dài Hạn

- [ ] Machine Learning enhancement
- [ ] Real-time data integration
- [ ] Multi-factor model development

---

## 6. Tài Liệu Tham Khảo

### 6.1 Academic References

**Risk Analysis:**
1. Markowitz, H. (1952). "Portfolio Selection." *The Journal of Finance*, 7(1), 77-91.

2. Sharpe, W. F. (1964). "Capital Asset Prices: A Theory of Market Equilibrium under Conditions of Risk." *The Journal of Finance*, 19(3), 425-442.

3. Sharpe, W. F. (1966). "Mutual Fund Performance." *The Journal of Business*, 39(1), 119-138.

4. Jorion, P. (2007). *Value at Risk: The New Benchmark for Managing Financial Risk* (3rd ed.). McGraw-Hill.

5. Magdon-Ismail, M., & Atiya, A. F. (2004). "Maximum Drawdown." *Risk Magazine*, 17(10), 99-102.

**Core Analysis:**
6. Altman, E. I. (1968). "Financial Ratios, Discriminant Analysis and the Prediction of Corporate Bankruptcy." *The Journal of Finance*, 23(4), 589-609.

7. Piotroski, J. D. (2000). "Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers." *Journal of Accounting Research*, 38, 1-41.

8. Hyndman, R. J., & Fan, Y. (1996). "Sample Quantiles in Statistical Packages." *The American Statistician*, 50(4), 361-365.

**Industry Analysis:**
9. Basel Committee on Banking Supervision. (2011). *Basel III: A global regulatory framework for more resilient banks and banking systems*. Bank for International Settlements.

10. Ross, S. A., Westerfield, R. W., & Jordan, B. D. (2019). *Fundamentals of Corporate Finance* (13th ed.). McGraw-Hill Education.

### 6.2 Industry References

1. CFA Institute. (2020). *CFA Program Curriculum Level II*. Wiley.

2. Damodaran, A. (2012). *Investment Valuation: Tools and Techniques for Determining the Value of Any Asset* (3rd ed.). Wiley Finance.

3. Reilly, F. K., & Brown, K. C. (2011). *Investment Analysis and Portfolio Management* (10th ed.). South-Western Cengage Learning.

4. Stowe, J. D., Robinson, T. R., Pinto, J. E., & McLeavey, D. W. (2007). *Equity Asset Valuation*. CFA Institute Investment Series.

### 6.3 Vietnam Market References

1. State Securities Commission of Vietnam. (2020). *Vietnamese Securities Law and Regulations*.

2. Ho Chi Minh City Stock Exchange. (2023). *Listing Rules and Disclosure Requirements*.

3. Hanoi Stock Exchange. (2023). *Trading Rules and Market Operations*.

4. Vietnam Association of Certified Public Accountants. (2019). *Vietnamese Accounting Standards (VAS)*.

---

## 7. Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024-01 | Initial release - Core analysis methods |
| 2.0 | 2026-02-15 | Industry-specific analysis, academic documentation |
| 2.1 | 2026-02-15 | **Phase 8 Documentation Sync** |
| | | - Added Risk Analysis Module (Volatility, Beta, VaR, Sharpe, MDD) |
| | | - Added Data Contract documentation (column mappings, unit conventions) |
| | | - Added Peer Benchmark methodology (percentiles, median, p25, p75) |
| | | - Disabled Industries documentation (Banking, Insurance, Pharma) |
| | | - Active Industry Modules (RE, Manufacturing, Retail, Tech, Oil&Gas, Aviation, Utilities) |
| | | - Updated academic references (10 academic sources) |
| | | - Added Vietnam market references |
| 2.2 | 2026-02-17 | **Documentation & Portability Fixes** |
| | | - Fixed: Percentile method now uses linear interpolation type-7 (not simple indexing) |
| | | - Fixed: Peer benchmark uses median (not AVG) for industry comparison |
| | | - Fixed: Hard-coded paths in metric_calculator.py now use relative paths |
| | | - Fixed: SQLite compatibility issues in data_qa_checks.py (YEAR → strftime) |
| | | - Fixed: Column name mismatches (equity_total, liabilities_total) |
| | | - Updated: Validity rules documentation clarifies input vs output validation |

---

## 8. Data Sources & Assumptions

### 8.1 Primary Data Sources

**Financial Statements:**
- Balance Sheet (Bảng Cân Đối Kế Toán)
- Income Statement (Báo Cáo Kết Quả Kinh Doanh)
- Cash Flow Statement (Báo Cáo Lưu Chuyển Tiền Tệ)
- Financial Ratios (Các Chỉ Số Tài Chính)

**Market Data:**
- Stock Price History (Lịch sử giá cổ phiếu): Daily OHLCV
- VNINDEX Index Data (Dữ liệu chỉ số VNINDEX)
- Market Capitalization (Vốn hóa thị trường)

**Industry Data:**
- ICB Industry Classification (Phân loại ngành ICB)
- Peer Group Financials (Tài chính nhóm đối thủ)

### 8.2 Key Assumptions

**Trading Calendar:**
- 252 trading days per year (NYSE convention for Vietnam)
- Quarterly reports: Q1, Q2, Q3, Q4 (FullYear)
- Fiscal year alignment with calendar year

**Risk Parameters:**
- Risk-free rate: 5% per annum (Vietnam government bond yield)
- VaR confidence levels: 95%, 99%
- Volatility periods: 30-day, 90-day, 1-year

**Accounting Standards:**
- Vietnamese Accounting Standards (VAS)
- IFRS convergence (partial adoption)

### 8.3 Data Quality Flags

**Missing Data Handling:**
- `None` values: Treated as missing (not zero)
- Safe calculation functions: Return `None` instead of raising errors
- Partial scoring: Available criteria scored, missing flagged

**Data Validation:**
- Positive value checks for assets, revenue, equity
- Ratio validation: -10 ≤ ratio ≤ 1000 (extreme but valid range)
- Zero-division protection: All division operations guarded

---

## 9. Liên Hệ & Đóng Góp

Để đóng góp ý kiến hoặc báo cáo vấn đề:
1. Tạo issue trên repository
2. Gửi pull request với improvements
3. Liên hệ qua email cho questions cụ thể

**Citation:**
```
Financial Analysis Engine v2.1. (2026). Methodology White Paper.
Vietnamese Stock Market Analysis System.
https://github.com/your-repo
```

---

*Document Version: 2.2.0*
*Last Updated: 2026-02-17*
*Authors: Core Analysis Team, Risk Analysis Team, Industry Analysis Team*
