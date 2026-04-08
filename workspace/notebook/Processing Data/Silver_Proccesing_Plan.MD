# PLAN XỬ LÝ DỮ LIỆU AIRLINE (SILVER LAYER)

## 1. Làm sạch Null (Universal Clean)
- Convert toàn bộ các giá trị rác: `\N`, `None`, `null`, `UNKNOWN`, `N/A` và chuỗi rỗng thành giá trị `NULL` (hoặc `NaN` trong Pandas).
- **Lưu ý**: Riêng với Airline, cột `iata` và `icao` rất hay dính `\N`.

## 2. Xử lý String & Chuẩn hóa
- **Trimming**: Thực hiện `strip()` khoảng trắng cho tất cả các cột văn bản (`name`, `country`, `callsign`).
- **Casing**: Viết hoa toàn bộ (`UPPER`) cho mã `icao` và `iata`.

## 3. Validate & Filter (Rây dữ liệu sạch)
- **Chỉ giữ các dòng có `country` NOT NULL**: Vì đây là chiều phân tích quan trọng.
- **Kiểm tra mã định danh (Business Keys)**:
  - Chỉ giữ các dòng có `icao` dài đúng **3 ký tự** (Lưu ý: Airline dùng 3 ký tự, Airport mới dùng 4).
  - Bổ sung: Kiểm tra `iata` nếu có thì phải dài đúng **2 ký tự**. Nếu sai độ dài, chuyển `iata` về `NULL` thay vì xóa cả dòng (vì vẫn còn `icao` để định danh).
- **Loại bỏ dòng lỗi**: Xóa các dòng mà cả `iata` và `icao` đều là `NULL`.

## 4. Transform Logic
- **Chuẩn hóa `active`**:
  - Convert `Y` $\rightarrow$ `True`, `N` & `n` $\rightarrow$ `False`.
- **Lọc trạng thái (Optional)**: Nếu chỉ phân tích các hãng đang hoạt động để làm Gold Layer sau này, hãy lọc `active == True`.

## 5. Schema Enforcement (Ép kiểu dữ liệu)
- **`airline_id`**: Chuyển sang `Int64` (Nullable Integer).
- **`active`**: Chuyển sang kiểu `Boolean`.
- **Các cột còn lại**: Đảm bảo là `Varchar` hoặc `String`.

## 6. Drop Columns (Loại bỏ cột thừa)
- **Bỏ `alias`**: Do chứa quá nhiều giá trị Null (>90%).
- **Bỏ `callsign`**: Nếu không có nhu cầu phân tích về liên lạc không lưu hoặc định danh chuyến bay thực tế.

---

# PLAN XỬ LÝ DỮ LIỆU AIRPORT (SILVER LAYER)

## 1. Làm sạch Null (Universal Clean)
- Convert toàn bộ các giá trị rác: `\N`, `None`, `null`, `UNKNOWN`, `N/A` và chuỗi rỗng thành giá trị `NULL` (hoặc `NaN` trong Pandas).
- **Mục tiêu**: Đảm bảo các hàm thống kê (`COUNT`, `AVG`) sau này hoạt động chính xác.

## 2. Xử lý String & Chuẩn hóa
- **Trimming**: `strip()` khoảng trắng cho tất cả các cột văn bản (`name`, `municipality`, `country`,...).
- **Casing**: Viết hoa toàn bộ (`UPPER`) cho mã `icao` và `iata`.
- **IATA Refinement**: Nếu `iata` có độ dài khác **3**, chuyển về `NULL` (vì 90% dữ liệu này là rác hoặc không có mã thương mại).

## 3. Validate & Filter (Rây dữ liệu sạch)
- **Loại bỏ sân bay đóng cửa**: `WHERE type != 'closed'` (Tránh làm nhiễu các phân tích về hạ tầng hiện hữu).
- **Kiểm tra ICAO**: Chỉ giữ các dòng có `icao` dài đúng **4 ký tự** (Đây là Business Key của bảng Airport).
- **Kiểm tra Tọa độ (Geospatial Validation)**:
  - `lat` phải nằm trong khoảng `[-90, 90]`.
  - `lon` phải nằm trong khoảng `[-180, 180]`.
  - Loại bỏ các dòng có tọa độ `(0, 0)` nếu không nằm ở vị trí địa lý hợp lý.
- **Bắt buộc**: `country` và `name` không được `NULL`.

## 4. Transform Logic
- **Phân nhóm Type (Optional)**: Có thể tạo thêm cột `is_commercial` (`True` nếu `type` là `medium_airport` hoặc `large_airport`).
- **Định dạng Múi giờ**: Đảm bảo `gmt_offset` là số (ví dụ: `5.5`, `-8.0`) để có thể cộng trừ thời gian sau này ở Gold Layer.

## 5. Schema Enforcement (Ép kiểu dữ liệu)
- **Nhóm Số thực (Double/Float)**: `lat`, `lon`.
- **Nhóm Số nguyên (Integer)**: `alt` (độ cao), `gmt_offset` (nếu không có số lẻ), `service`.
- **Nhóm Chuỗi (Varchar)**: `icao`, `iata`, `name`, `type`, `country`, `continent`, `region`, `municipality`, `timezone`.

## 6. Drop Columns (Loại bỏ cột thừa)
- Bỏ các cột có tỷ lệ lỗi cực cao hoặc không có giá trị phân tích hệ thống: `home`, `wiki`, `gps`, `local`, `restriction`, `activation`.

---

# PLAN XỬ LÝ DỮ LIỆU COUNTRY (SILVER LAYER)

## 1. Làm sạch Null (Universal Clean)
- Convert toàn bộ các giá trị rác tiềm ẩn: `\N`, `None`, `null`, `UNKNOWN`, `N/A` và chuỗi rỗng thành giá trị `NULL`.
- **Mục tiêu**: Mặc dù EDA cho thấy 0% null, bước này vẫn cần thiết để đảm bảo tính an toàn (Data Integrity) khi có dữ liệu mới đổ vào Bronze sau này.

## 2. Xử lý String & Chuẩn hóa
- **Trimming**: Thực hiện `strip()` khoảng trắng cho tất cả các cột văn bản (`country_code`, `country_name`, `continent`). Đây là bước quan trọng nhất để tránh lỗi khi JOIN với bảng Airport/Airline.
- **Casing**: Viết hoa toàn bộ (`UPPER`) cho mã `country_code` và `continent`.
- **Consistency**: Đảm bảo mã quốc gia (ISO Code) có độ dài đồng nhất (2 hoặc 3 ký tự tùy theo chuẩn bạn chọn từ Bronze).

## 3. Validate & Filter (Rây dữ liệu sạch)
- **Kiểm tra khóa chính (Primary Key)**: Đảm bảo `country_key` là duy nhất và NOT NULL.
- **Kiểm tra Business Key**: Chỉ giữ các dòng có `country_code` và `country_name` hợp lệ (không được `NULL`).
- **Deduplication**: Loại bỏ bất kỳ dòng nào bị trùng lặp hoàn toàn về mã quốc gia (Dữ liệu 250 dòng hiện tại của bạn đã đạt chuẩn này).

## 4. Transform Logic
- **Fix Continent Names**: Chuẩn hóa tên châu lục để đồng bộ với các tiêu chuẩn báo cáo quốc tế (ví dụ: `Antarctic` $\rightarrow$ `Antarctica`).
- **Region Mapping (Optional)**: Nếu cần phân tích sâu hơn về khu vực (như Đông Nam Á, Bắc Âu), có thể bổ sung logic mapping dựa trên `country_name` ở bước này.

## 5. Schema Enforcement (Ép kiểu dữ liệu)
- **Nhóm Số nguyên (Integer)**: `country_key` (Định danh duy nhất).
- **Nhóm Chuỗi (Varchar)**: `country_code` (Mã định danh), `country_name` (Tên đầy đủ), `continent` (Châu lục).

## 6. Drop Columns (Loại bỏ cột thừa)
- **Giữ nguyên toàn bộ**: Vì bảng Country hiện tại chỉ bao gồm 4 cột cơ bản và tất cả đều có ý nghĩa quan trọng để làm bảng Danh mục (Dimension Table) tại tầng Gold Layer.

---

# PLAN XỬ LÝ DỮ LIỆU FLIGHTS & WEATHER (SILVER LAYER)

## 1. Làm sạch Null & Giá trị rác (Universal Clean)
- **Xử lý Null**: Dù kết quả EDA hiện tại cho thấy tỷ lệ Null thấp, vẫn cần thực hiện `COALESCE` hoặc replace các chuỗi rác (`\N`, `None`) về `NULL` thật sự cho các cột Weather.
- **Xử lý NaN**: Chuyển đổi các giá trị `is_nan` ở các cột tọa độ và thời tiết về `NULL`.

## 2. Xử lý String & Chuẩn hóa
- **Trimming**: `strip()` khoảng trắng cho `op_carrier`, `origin`, `dest`.
- **Casing**: Đảm bảo mã sân bay và mã hãng bay luôn ở dạng UPPERCASE.
- **Flight Number**: Chuyển `op_carrier_fl_num` từ dạng Double (ví dụ: `123.0`) sang chuỗi định dạng chuẩn (ví dụ: `"123"`).

## 3. Validate & Filter (Bước quan trọng nhất - "Cuộc thau rửa lớn")
- **Loại bỏ lỗi trình tự thời gian**:
  - `WHERE dep_time <= wheels_off` (Máy bay phải cất cánh sau khi rời cổng).
  - `WHERE wheels_off < wheels_on` (Máy bay không thể hạ cánh trước khi cất cánh - Xử lý 319k lỗi `err_flight_backward`).
  - `WHERE wheels_on <= arr_time` (Hạ cánh xong mới tính là đến nơi).
- **Lọc Air Time**: Loại bỏ các dòng có `air_time <= 0` hoặc `air_time > 1440` (một ngày).
- **Xử lý Outlier Delay cực đoan**: 
  - Loại bỏ hoặc giới hạn (Cap) các chuyến bay có `arr_delay > 1440` (delay quá 24 tiếng). Những kỷ lục như 3777 phút (~63 tiếng) thường là lỗi nhập liệu hoặc các sự cố đặc biệt không có tính đại diện cho Model ML.

## 4. Transform Logic (Feature Engineering cho Silver)
- **Thời gian chi tiết**: Trích xuất `dep_hour`, `is_weekend` (từ `day_of_week`), và `season` để model dễ học.
- **Phân loại thời tiết**: Tạo cột `wind_category` (Light, Moderate, Strong, Storm) dựa trên `o_wspd` như logic EDA.
- Tạo cột `is_rainy` nếu `o_prcp > 0`.
- **Gắn nhãn Target**: Tạo cột `is_delayed` (`True` nếu `arr_delay > 15`) làm biến mục tiêu cho model Classification.

## 5. Schema Enforcement (Ép kiểu dữ liệu)
- **Integer**: `month`, `day_of_month`, `day_of_week`, `origin_index`, `dest_index`, `flights`.
- **Varchar**: `op_carrier`, `op_carrier_fl_num`, `origin`, `dest`.
- **Double**: Tất cả các cột Weather (`temp`, `prcp`, `wspd`) và Delays.
- **Timestamp**: Giữ nguyên múi giờ cho các cột thời gian.

## 6. Drop Columns (Loại bỏ cột thừa)
- **Loại bỏ các cột không có giá trị dự báo hoặc gây "leak" (biết trước kết quả)**: `taxi_out`, `taxi_in`, `wheels_off`, `wheels_on`, `actual_elapsed_time` (vì những thông tin này chỉ có sau khi chuyến bay đã diễn ra, không dùng để dự báo trước được).
- **Mục tiêu**: Chỉ giữ lại các "Features" có thể biết được tại thời điểm cất cánh.
