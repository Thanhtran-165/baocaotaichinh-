"""
Module cập nhật dữ liệu từ VNSTOCK API vào database
"""

import pandas as pd
import logging
from typing import List, Dict, Optional
from datetime import datetime
try:
    from vnstock import Listing
except ImportError:
    print("Cần cài đặt vnstock: pip install vnstock")
    Listing = None

logger = logging.getLogger(__name__)

class DataUpdater:
    """
    Class chịu trách nhiệm cập nhật dữ liệu từ VNSTOCK API
    """
    
    def __init__(self, db_connection):
        """
        Khởi tạo updater
        
        Args:
            db_connection: Kết nối database SQLite
        """
        self.conn = db_connection
        self.listing = Listing(source='VCI') if Listing else None
        
        if not self.listing:
            raise ImportError("Không thể import vnstock. Vui lòng cài đặt: pip install vnstock")
    
    def update_all_symbols(self) -> int:
        """
        Cập nhật tất cả mã chứng khoán
        
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info("Bắt đầu cập nhật tất cả mã chứng khoán...")
            
            # Lấy dữ liệu từ API
            df = self.listing.all_symbols()
            
            if df.empty:
                logger.warning("Không có dữ liệu từ API")
                return 0
            
            # Debug: In cấu trúc DataFrame
            logger.info(f"Cấu trúc DataFrame all_symbols: {df.columns.tolist()}")
            logger.info(f"Số dòng: {len(df)}")
            
            # In vài dòng đầu để kiểm tra cấu trúc dữ liệu
            if len(df) > 0:
                logger.info("Dữ liệu mẫu:")
                for i in range(min(3, len(df))):
                    logger.info(f"  Dòng {i}: {df.iloc[i].to_dict()}")
            
            # Chuẩn bị dữ liệu
            records = []
            delisted_count = 0  # Counter cho delisted (để log)

            for _, row in df.iterrows():
                # Lấy dữ liệu từ các cột theo vị trí để tránh lỗi tên cột
                ticker = str(row.iloc[0]) if hasattr(row, 'iloc') else str(row[df.columns[0]])
                organ_name = str(row.iloc[1]) if len(df.columns) > 1 and hasattr(row, 'iloc') else str(row.get(df.columns[1], '')) if len(df.columns) > 1 else ''

                # Xác định trạng thái niêm yết (listed/delisted)
                status = 'listed'  # Mặc định là listed

                # Kiểm tra các trường có thể chứa thông tin delisted
                if hasattr(row, 'iloc') and len(df.columns) > 2:
                    row_dict = row.to_dict() if hasattr(row, 'to_dict') else row

                    # Priority 1: Kiểm tra delisted_date (quan trọng nhất)
                    for field in ['delisted_date', 'expiry_date', 'ngay_huy_niem_yet', 'remove_date', 'huy_niem_yet']:
                        if field in df.columns:
                            val = row_dict.get(field)
                            if pd.notna(val) and str(val).strip() != '' and str(val).lower() != 'nan':
                                status = 'delisted'
                                break

                    # Priority 2: Kiểm tra status fields nếu chưa delisted
                    if status == 'listed':
                        for field in ['status', 'listing_status', 'trang_thai', 'state', 'floor_status']:
                            if field in df.columns:
                                val = row_dict.get(field)
                                if pd.notna(val):
                                    val_str = str(val).lower().strip()
                                    if val_str in ['delisted', 'huy_niem_yet', 'cancelled', 'suspended']:
                                        status = 'delisted'
                                        break

                # ✅ MỚI: CHỈ LƯU LISTED STOCKS - Bỏ qua delisted
                if status == 'delisted':
                    delisted_count += 1
                    logger.debug(f"  {ticker}: Bỏ qua (delisted)")
                    continue  # ← Skip delisted stocks

                # Chỉ thêm vào records nếu là listed
                records.append({
                    'ticker': ticker,
                    'organ_name': organ_name,
                    'en_organ_name': '',
                    'organ_short_name': '',
                    'en_organ_short_name': '',
                    'com_type_code': 'STOCK',
                    'status': 'listed'  # ← Always listed now
                })

            # Xóa dữ liệu cũ và chèn mới
            self.conn.execute("DELETE FROM stocks")

            for record in records:
                self.conn.execute('''
                    INSERT INTO stocks (ticker, organ_name, en_organ_name,
                                       organ_short_name, en_organ_short_name,
                                       com_type_code, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    record['ticker'], record['organ_name'], record['en_organ_name'],
                    record['organ_short_name'], record['en_organ_short_name'],
                    record['com_type_code'], record['status']
                ))

            self.conn.commit()

            # Thống kê
            listed_count = len(records)

            logger.info(f"✅ Đã cập nhật {listed_count} mã chứng khoán đang niêm yết:")
            logger.info(f"   - Đang niêm yết (listed): {listed_count}")
            logger.info(f"   - Đã bỏ qua (delisted): {delisted_count}")

            return len(records)
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật tất cả mã chứng khoán: {e}")
            self.conn.rollback()
            return 0
    
    def update_symbols_by_exchange(self) -> int:
        """
        Cập nhật thông tin cổ phiếu theo sàn
        
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info("Bắt đầu cập nhật cổ phiếu theo sàn...")
            
            # Lấy dữ liệu từ API
            df = self.listing.symbols_by_exchange()
            
            if df.empty:
                logger.warning("Không có dữ liệu từ API")
                return 0
            
            # Debug: In cấu trúc DataFrame
            logger.info(f"Cấu trúc DataFrame symbols_by_exchange: {df.columns.tolist()}")
            logger.info(f"Số dòng: {len(df)}")
            
            # Xóa dữ liệu cũ
            self.conn.execute("DELETE FROM stock_exchange")
            
            # Chuẩn bị và chèn dữ liệu mới
            count = 0
            for _, row in df.iterrows():
                try:
                    # Lấy exchange từ API và chuẩn hóa
                    exchange = row['exchange']
                    
                    # Debug: In ra một vài giá trị exchange để kiểm tra
                    if count < 5:
                        logger.info(f"Exchange từ API: {exchange} (cho symbol: {row['symbol']})")
                    
                    self.conn.execute('''
                        INSERT OR IGNORE INTO stock_exchange
                        (ticker, exchange, id, type)
                        VALUES (?, ?, ?, ?)
                    ''', (
                        row['symbol'], exchange,
                        row.get('id', ''), row.get('type', '')
                    ))
                    count += 1
                except Exception as e:
                    logger.warning(f"Lỗi chèn bản ghi {row.get('symbol', 'unknown')}: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Đã cập nhật {count} bản ghi cổ phiếu theo sàn")
            return count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật cổ phiếu theo sàn: {e}")
            self.conn.rollback()
            return 0
    
    def update_indices(self) -> int:
        """
        Cập nhật thông tin các chỉ số
        
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info("Bắt đầu cập nhật thông tin chỉ số...")
            
            # Sử dụng dữ liệu mặc định vì method all_indices không tồn tại
            # Danh sách chỉ số mặc định
            default_indices = [
                ('VN30', 'VN30', '30 cổ phiếu vốn hóa lớn nhất & thanh khoản tốt nhất', 'HOSE Indices', 5, None),
                ('VN100', 'VN100', '100 cổ phiếu có vốn hoá lớn nhất HOSE', 'HOSE Indices', 8, None),
                ('HNX30', 'HNX30', '30 cổ phiếu có vốn hóa lớn nhất HNX', 'VNX Indices', 4, None),
                ('VNMidCap', 'VNMID', 'Mid-Cap Index - nhóm cổ phiếu vốn hóa trung bình', 'HOSE Indices', 6, None),
                ('VNSmallCap', 'VNSML', 'Small-Cap Index - nhóm cổ phiếu vốn hóa nhỏ', 'HOSE Indices', 7, None)
            ]
            
            count = 0
            for index_data in default_indices:
                try:
                    self.conn.execute('''
                        INSERT OR REPLACE INTO indices 
                        (index_code, index_name, description, group_name, index_id, sector_id)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', index_data)
                    count += 1
                except Exception as e:
                    logger.warning(f"Lỗi chèn chỉ số {index_data[0]}: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Đã cập nhật {count} chỉ số")
            return count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật chỉ số: {e}")
            self.conn.rollback()
            return 0
    
    def update_stock_indices(self) -> int:
        """
        Cập nhật quan hệ cổ phiếu - chỉ số cho các chỉ số chính
        
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info("Bắt đầu cập nhật quan hệ cổ phiếu - chỉ số...")
            
            # Danh sách các chỉ số chính cần cập nhật
            main_indices = ['VN30', 'VN100', 'HNX30', 'VNMidCap', 'VNSmallCap']
            
            # Xóa dữ liệu cũ
            self.conn.execute("DELETE FROM stock_index")
            
            total_count = 0
            for index_code in main_indices:
                try:
                    # Lấy cổ phiếu theo chỉ số
                    symbols = self.listing.symbols_by_group(index_code)
                    
                    if symbols.empty:
                        logger.warning(f"Không có dữ liệu cho chỉ số {index_code}")
                        continue
                    
                    # Chèn vào database
                    for symbol in symbols:
                        self.conn.execute('''
                            INSERT OR IGNORE INTO stock_index (ticker, index_code)
                            VALUES (?, ?)
                        ''', (symbol, index_code))
                        total_count += 1
                    
                    logger.info(f"Đã cập nhật {len(symbols)} cổ phiếu cho chỉ số {index_code}")
                    
                except Exception as e:
                    logger.error(f"Lỗi cập nhật chỉ số {index_code}: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Tổng cộng đã cập nhật {total_count} quan hệ cổ phiếu - chỉ số")
            return total_count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật quan hệ cổ phiếu - chỉ số: {e}")
            self.conn.rollback()
            return 0
    
    def update_industries(self) -> int:
        """
        Cập nhật thông tin ngành ICB
        
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info("Bắt đầu cập nhật thông tin ngành ICB...")
            
            # Lấy danh sách ngành
            df = self.listing.industries_icb()
            
            if df.empty:
                logger.warning("Không có dữ liệu ngành từ API")
                return 0
            
            count = 0
            for _, row in df.iterrows():
                try:
                    self.conn.execute('''
                        INSERT OR REPLACE INTO industries 
                        (icb_code, icb_name, en_icb_name, level)
                        VALUES (?, ?, ?, ?)
                    ''', (
                        row['icb_code'], row['icb_name'], 
                        row.get('en_icb_name', ''), row.get('level', 0)
                    ))
                    count += 1
                except Exception as e:
                    logger.warning(f"Lỗi chèn ngành {row.get('icb_code', 'unknown')}: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Đã cập nhật {count} ngành")
            return count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật ngành: {e}")
            self.conn.rollback()
            return 0
    
    def update_stock_industries(self) -> int:
        """
        Cập nhật quan hệ cổ phiếu - ngành
        
        Returns:
            int: Số bản ghi đã cập nhật
        """
        try:
            logger.info("Bắt đầu cập nhật quan hệ cổ phiếu - ngành...")
            
            # Lấy dữ liệu cổ phiếu theo ngành
            df = self.listing.symbols_by_industries()
            
            if df.empty:
                logger.warning("Không có dữ liệu cổ phiếu theo ngành từ API")
                return 0
            
            # Xóa dữ liệu cũ
            self.conn.execute("DELETE FROM stock_industry")
            
            count = 0
            for _, row in df.iterrows():
                try:
                    self.conn.execute('''
                        INSERT OR IGNORE INTO stock_industry 
                        (ticker, icb_code, icb_name2, en_icb_name2, 
                         icb_name3, en_icb_name3, icb_name4, en_icb_name4,
                         icb_code1, icb_code2, icb_code3, icb_code4)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        row['symbol'], row.get('icb_code3', ''),
                        row.get('icb_name2', ''), row.get('en_icb_name2', ''),
                        row.get('icb_name3', ''), row.get('en_icb_name3', ''),
                        row.get('icb_name4', ''), row.get('en_icb_name4', ''),
                        row.get('icb_code1', ''), row.get('icb_code2', ''),
                        row.get('icb_code3', ''), row.get('icb_code4', '')
                    ))
                    count += 1
                except Exception as e:
                    logger.warning(f"Lỗi chèn quan hệ ngành cho {row.get('symbol', 'unknown')}: {e}")
                    continue
            
            self.conn.commit()
            logger.info(f"Đã cập nhật {count} quan hệ cổ phiếu - ngành")
            return count
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật quan hệ cổ phiếu - ngành: {e}")
            self.conn.rollback()
            return 0
    
    def update_all_data(self) -> Dict[str, int]:
        """
        Cập nhật tất cả dữ liệu từ VNSTOCK API
        
        Returns:
            Dict[str, int]: Số lượng bản ghi đã cập nhật cho từng bảng
        """
        results = {}
        
        try:
            # Cập nhật theo thứ tự để đảm bảo ràng buộc khóa ngoại
            results['stocks'] = self.update_all_symbols()
            results['exchanges'] = self.update_symbols_by_exchange()
            results['indices'] = self.update_indices()
            results['industries'] = self.update_industries()
            results['stock_index'] = self.update_stock_indices()
            results['stock_industry'] = self.update_stock_industries()
            
            logger.info("Hoàn thành cập nhật tất cả dữ liệu")
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật tất cả dữ liệu: {e}")
        
        return results
    
    def update_stocks_and_price_history(self, start_date: str = '2000-01-01',
                                     end_date: str = None) -> Dict[str, int]:
        """
        Cập nhật thông tin cổ phiếu và dữ liệu giá lịch sử trong một dòng công việc liên tục
        
        Args:
            start_date: Ngày bắt đầu cho dữ liệu giá
            end_date: Ngày kết thúc cho dữ liệu giá
            
        Returns:
            Dict[str, int]: Kết quả cập nhật cho từng bước
        """
        results = {}
        
        try:
            logger.info("=== BẮT ĐẦU CẬP NHẬT TOÀN BỘ DỮ LIỆU CỔ PHIẾU VÀ GIÁ LỊCH SỬ ===")
            
            # Bước 1: Cập nhật thông tin cổ phiếu (bao gồm cả trạng thái listed/delisted)
            logger.info("Bước 1: Cập nhật thông tin cổ phiếu...")
            results['stocks_info'] = self.update_all_symbols()
            
            # Bước 2: Cập nhật thông tin sàn giao dịch
            logger.info("Bước 2: Cập nhật thông tin sàn giao dịch...")
            results['exchanges'] = self.update_symbols_by_exchange()
            
            # Bước 3: Cập nhật chỉ số
            logger.info("Bước 3: Cập nhật thông tin chỉ số...")
            results['indices'] = self.update_indices()
            
            # Bước 4: Cập nhật ngành
            logger.info("Bước 4: Cập nhật thông tin ngành...")
            results['industries'] = self.update_industries()
            
            # Bước 5: Cập nhật quan hệ cổ phiếu - chỉ số
            logger.info("Bước 5: Cập nhật quan hệ cổ phiếu - chỉ số...")
            results['stock_indices'] = self.update_stock_indices()
            
            # Bước 6: Cập nhật quan hệ cổ phiếu - ngành
            logger.info("Bước 6: Cập nhật quan hệ cổ phiếu - ngành...")
            results['stock_industries'] = self.update_stock_industries()
            
            # Bước 7: Cập nhật dữ liệu giá lịch sử cho cổ phiếu đang niêm yết
            logger.info("Bước 7: Cập nhật dữ liệu giá lịch sử cho cổ phiếu đang niêm yết...")
            from .price_history_updater import PriceHistoryUpdater
            price_updater = PriceHistoryUpdater(self.conn)
            price_results = price_updater.update_all_stocks_price_history(start_date, end_date)
            results['price_history'] = price_results
            
            # Thống kê kết quả
            total_stocks = results['stocks_info']
            total_price_records = sum(price_results.values()) if price_results else 0
            listed_stocks = sum(1 for status in [row[0] for row in self.conn.execute("SELECT status FROM stocks").fetchall()] if status == 'listed')
            delisted_stocks = total_stocks - listed_stocks
            
            logger.info("=== KẾT QUẢ CẬP NHẬT ===")
            logger.info(f"Tổng cổ phiếu: {total_stocks}")
            logger.info(f"- Đang niêm yết: {listed_stocks}")
            logger.info(f"- Đã hủy niêm yết: {delisted_stocks}")
            logger.info(f"Dữ liệu giá lịch sử: {total_price_records} bản ghi")
            
            logger.info("Hoàn thành cập nhật toàn bộ dữ liệu cổ phiếu và giá lịch sử!")
            
        except Exception as e:
            logger.error(f"Lỗi cập nhật toàn bộ dữ liệu: {e}")
        
        return results