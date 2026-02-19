#!/usr/bin/env python3
"""One-off script để thêm rate limit checking vào tất cả methods."""

file_path = 'stock_database/company_info_updater.py'

# Đọc file
with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Tìm tất cả các dòng cần thêm rate limit (sau logger.info(...) và trước Company() call)
new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    new_lines.append(line)

    # Nếu tìm thấy logger.info với "Bắt đầu cập nhật"
    if 'logger.info(f"Bắt đầu cập nhật' in line:
        # Thêm dòng trống nếu chưa có
        if i + 1 < len(lines) and lines[i + 1].strip() != '':
            new_lines.append('\n')

        # Thêm comment và rate limit check
        new_lines.append('            # Check rate limit trước khi gọi API\n')
        new_lines.append('            self._check_rate_limit()\n')

        # Nếu dòng tiếp theo là trống thì giữ lại
        if i + 1 < len(lines) and lines[i + 1].strip() == '':
            i += 1  # Bỏ qua dòng trống đã thêm

    i += 1

# Ghi lại file
with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("✅ Đã thêm rate limit checking!")
print("📝 Kiểm tra file để xác nhận:")
print(f"   cat {file_path} | grep -A 2 'Bắt đầu cập nhật' | head -20")
