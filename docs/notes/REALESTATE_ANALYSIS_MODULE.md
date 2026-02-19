# Real Estate Analysis Module

## Tổng quan

Module chuyên biệt phân tích ngành Bất động sản (BĐS) với các chỉ số đặc thù của ngành này. Module được phát triển trong khuôn khổ Phase 2 của dự án phân tích tài chính Việt Nam.

**File:** `/webapp/analysis/realestate_analysis.py`

## Tính năng chính

### 1. Chỉ số Hàng tồn kho (Inventory Metrics)

#### 1.1 Tỷ lệ Hàng tồn kho/Tổng tài sản (Inventory/Total Assets Ratio)
- **Ý nghĩa:** Đánh giá mức độ đầu tư vào hàng tồn kho (dự án đang phát triển)
- **Chuẩn ngành:**
  - 40-70%: Bình thường cho doanh nghiệp phát triển BĐS
  - > 70%: Cần xem xét tốc độ vòng quay tồn kho
  - < 40%: Giai đoạn giữa các dự án hoặc mô hình dịch vụ BĐS
- **Đặc thù ngành:** Doanh nghiệp BĐS thường có tỷ lệ tồn kho cao hơn các ngành khác

#### 1.2 Chất lượng hàng tồn kho dự án (Project Inventory Quality)
Phân tích cấu trúc hàng tồn kho:
- Hàng tồn kho/Tổng tài sản
- Đầu tư dài hạn/Tổng tài sản (bao gồm đất và dự án đang phát triển)

### 2. Chỉ số Đòn bẩy (Leverage Metrics)

#### 2.1 Đòn bẩy nợ (Debt/Equity)
- **Chuẩn ngành BĐS:**
  - < 100%: Conservative (Thận trọng)
  - 100-200%: Normal (Bình thường cho BĐS)
  - 200-300%: Aggressive (Mở rộng mạnh)
  - > 300%: Risky (Rủi ro cao)
- **Lưu ý:** Doanh nghiệp BĐS thường có đòn bẩy cao hơn các ngành khác

#### 2.2 Interest Coverage Ratio
- **Công thức:** EBIT / Interest Expense
- **Chuẩn:**
  - > 3.0: Safe (An toàn)
  - 1.5-3.0: Adequate (Đủ)
  - < 1.5: Risky (Rủi ro)
- **Ý nghĩa:** Chỉ số quan trọng nhất đánh giá khả năng phục vụ nợ

### 3. Chỉ số Thanh khoản (Liquidity Metrics)

#### 3.1 Tiền mặt/Nợ ngắn hạn (Cash/Short-term Debt)
- **Chuẩn:**
  - > 1.0: Strong (Mạnh) - Dễ dàng thanh toán nợ ngắn hạn
  - 0.5-1.0: Adequate (Đủ) - Có đủ thanh khoản cơ bản
  - < 0.5: Liquidity Risk (Rủi ro thanh khoản)
- **Đặc biệt quan trọng:** Trong giai đoạn thắt chặt tín dụng

#### 3.2 Vốn lưu động (Working Capital)
- **Công thức:** Current Assets - Current Liabilities
- **Ý nghĩa:** Đánh giá khả năng tự tài trợ hoạt động kinh doanh

### 4. Chỉ số Lợi nhuận (Profitability Metrics)

#### 4.1 Biên lợi nhuận gộp (Gross Margin)
- **Công thức:** (Revenue - COGS) / Revenue
- **Chuẩn ngành BĐS:**
  - > 40%: Excellent (Xuất sắc) - Dự án cao cấp
  - 25-40%: Good (Tốt) - Cạnh tranh trung bình
  - < 25%: Low (Thấp) - Áp lực cạnh tranh
- **Ý nghĩa:** Phản ánh chất lượng dự án và vị trí đắc địa

### 5. Mẫu hình ghi nhận Doanh thu (Revenue Recognition Pattern)

Phân tích:
- Biến động doanh thu (doanh thu theo dự án, không đều)
- So sánh doanh thu với tiền thu được từ khách hàng
- Chất lượng doanh thu (Cash-to-Revenue ratio)

### 6. RE Health Score (Điểm sức khỏe BĐS)

Đánh giá tổng quan với cấu trúc điểm số:
- **Thanh khoản (30%):** Cash/ST Debt, Current Ratio, Working Capital
- **Đòn bẩy (25%):** Debt/Equity, Interest Coverage
- **Thực hiện dự án (25%):** Inventory ratios, Gross Margin
- **Tăng trưởng (20%):** Revenue Growth, Asset Growth

**Thang điểm:**
- 80-100: Sức khỏe tốt
- 60-79: Sức khỏe khá
- 40-59: Sức khỏe trung bình
- < 40: Sức khỏe yếu

## Cách sử dụng

### Import module

```python
from webapp.analysis.realestate_analysis import analyze_real_estate_company
```

### Chuẩn bị dữ liệu

```python
financial_ratios = {
    "debt_to_equity": 1.8,
    "interest_coverage_ratio": 2.5,
    "current_ratio": 1.2,
    "gross_margin": 35.5
}

balance_sheet = {
    "total_assets": 5000_000_000_000,
    "inventory": 2800_000_000_000,
    "cash_and_equivalents": 400_000_000_000,
    "liabilities_current": 1800_000_000_000,
    "equity_total": 1800_000_000_000
}

income_statement = {
    "net_revenue": 1200_000_000_000,
    "gross_profit": 426_000_000_000,
    "operating_profit": 180_000_000_000,
    "revenue_growth": 15.5
}

cash_flow = {
    "net_cash_from_operating_activities": 350_000_000_000,
    "increase_decrease_receivables": 50_000_000_000
}
```

### Thực hiện phân tích

```python
result = analyze_real_estate_company(
    financial_ratios=financial_ratios,
    balance_sheet=balance_sheet,
    income_statement=income_statement,
    cash_flow=cash_flow
)
```

### Kết quả trả về

```python
{
    "metrics": {
        "inventory_to_total_assets": {
            "value": 0.56,
            "rating": "Bình thường",
            "label": "Tỷ lệ Hàng tồn kho/Tổng tài sản",
            "description": "...",
            "benchmark": "40-70%: Bình thường"
        },
        "debt_to_equity": {...},
        "cash_to_st_debt": {...},
        "interest_coverage": {...},
        "gross_margin": {...},
        "working_capital": {...}
    },
    "health_score": {
        "total_score": 66.0,
        "overall_rating": "Sức khỏe khá",
        "component_scores": {...}
    },
    "summary": {
        "key_strengths": [...],
        "key_risks": [...],
        "recommendations": [...]
    }
}
```

## Các hàm chính

### `analyze_real_estate_company()`
Hàm chính thực hiện phân tích toàn diện doanh nghiệp BĐS.

**Parameters:**
- `financial_ratios` (Dict): Các chỉ số tài chính
- `balance_sheet` (Dict): Bảng cân đối kế toán
- `income_statement` (Dict): Báo cáo kết quả kinh doanh
- `cash_flow` (Dict): Báo cáo lưu chuyển tiền tệ

**Returns:**
- Dict với tất cả chỉ số, ratings, và health score

### Các hàm tính toán chỉ số riêng lẻ

- `calculate_inventory_to_assets()`: Tỷ lệ tồn kho/tổng tài sản
- `calculate_project_inventory_quality()`: Chất lượng tồn kho dự án
- `calculate_debt_to_equity_re()`: Đòn bẩy nợ ngành BĐS
- `calculate_cash_to_st_debt()`: Thanh khoản tiền mặt/nợ ngắn hạn
- `calculate_interest_coverage()`: Khả năng chi trả lãi vay
- `calculate_gross_margin()`: Biên lợi nhuận gộp
- `analyze_revenue_recognition_pattern()`: Mẫu hình ghi nhận doanh thu
- `calculate_working_capital()`: Vốn lưu động
- `calculate_re_health_score()`: Điểm sức khỏe tổng hợp

## Xử lý dữ liệu thiếu

Module tự động xử lý các trường hợp:
- Dữ liệu thiếu (None)
- Chia cho 0
- Invalid values

Khi dữ liệu không có, chỉ số sẽ trả về:
```python
REMetric(
    value=None,
    rating="Không có dữ liệu",
    label="...",
    description="Không có dữ liệu...",
    benchmark=None
)
```

## Tích hợp với Web Application

Module đã được tích hợp vào package `webapp.analysis` và có thể được import:

```python
from webapp.analysis import analyze_real_estate_company
```

## Testing

Chạy test để kiểm tra chức năng:

```bash
python3 test_realestate_analysis.py
```

File test sẽ hiển thị đầy đủ kết quả phân tích với dữ liệu mẫu.

## So sánh với các ngành khác

### Đặc thù BĐS vs Các ngành khác:

1. **Tỷ lệ tồn kho cao hơn** (40-70% vs 10-30% ngành sản xuất)
2. **Đòn bẩy cao hơn** (100-200% bình thường vs < 100% ngành khác)
3. **Doanh thu theo dự án** (không đều, gợn sóng) vs doanh thu đều đặn
4. **Giai đoạn phát triển:** Thường có giai đoạn giữa dự án với tồn kho thấp

## Lưu ý khi sử dụng

1. **Bối cảnh thị trường:** Các chuẩn có thể thay đổi theo bối cảnh thị trường BĐS Việt Nam
2. **Giai đoạn chu kỳ:** Cần xem xét doanh nghiệp đang ở giai đoạn nào trong chu kỳ BĐS
3. **Phân khúc BĐS:** BĐS nhà ở, thương mại, và khu công nghiệp có các chuẩn khác nhau
4. **Vị trí địa lý:** BĐS tại TP.HCM, Hà Nội, và các tỉnh thành khác có biên lợi nhuận khác nhau

## Tài liệu tham khảo

- Vietnamese Real Estate Market Analysis Standards
- Industry-specific financial ratios for Real Estate
- Vietnam Accounting Standards for Real Estate Companies

## Phiên bản

- **Version:** 1.0
- **Date:** 2026-02-15
- **Author:** Phase 2 Implementation Team
- **Status:** Production Ready

---

**Địa chỉ file:** `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/webapp/analysis/realestate_analysis.py`
