# Dự án Phân tích Ảnh hưởng của Tiện ích đến Giá Bất động sản
## 🚀 Pipeline End-to-End: Thu thập Dữ liệu, Tiền xử lý, Định giá XGBoost, Giải thích SHAP & Streamlit Demo

Dự án **Real Estate Amenities & Price Analysis** là nghiên cứu phân tích tác động của các tiện ích xung quanh (trường học, chợ, siêu thị, bệnh viện, công viên, trung tâm thương mại...) tới giá trị của các loại hình Bất động sản (BĐS) tại khu vực TP.HCM.

> [!IMPORTANT]
> **Trạng thái hiện tại của Repository:**
> Repository hiện đã hoàn thiện pipeline đầy đủ gồm:
> 1. **Thu thập dữ liệu thô (Phase 1)** từ nền tảng Moso.vn (`src/crawlers/moso/`).
> 2. **Tiền xử lý & Tổng hợp đặc trưng (Phase 2)** lọc dữ liệu TP.HCM và trích xuất đặc trưng khoảng cách/mật độ tiện ích (`src/processer/`).
> 3. **Mô hình hóa & Giải thích (Phase 3)** dự đoán đơn giá bằng **XGBoost** và giải thích tác động từng đặc trưng bằng **SHAP** (`src/report/model.py`).
> 4. **Báo cáo & Demo tương tác (Phase 4)** xuất báo cáo **HTML Plotly** (`src/report/export_report.py`) và ứng dụng web **Streamlit** (`src/report/app.py`).

---

## 📋 Mục lục

1. [Giới thiệu dự án tổng thể](#1-giới-thiệu-dự-án-tổng-thể)
2. [Mục tiêu và Lộ trình dự án](#2-mục-tiêu-và-lộ-trình-dự-án)
3. [Phạm vi Dự án & Tính năng chính](#3-phạm-vi-dự-án--tính-năng-chính)
4. [Cấu trúc project](#4-cấu-trúc-project)
5. [Yêu cầu môi trường](#5-yêu-cầu-môi-trường)
6. [Hướng dẫn cài đặt `uv`](#6-hướng-dẫn-cài-đặt-uv)
7. [Hướng dẫn thiết lập môi trường bằng `uv`](#7-hướng-dẫn-thiết-lập-môi-trường-bằng-uv)
8. [Hướng dẫn cài đặt dependencies bằng `uv`](#8-hướng-dẫn-cài-đặt-dependencies-bằng-uv)
9. [Hướng dẫn thêm / xóa thư viện bằng `uv`](#9-hướng-dẫn-thêm--xóa-thư-viện-bằng-uv)
10. [Hướng dẫn chạy crawler (Phase 1)](#10-hướng-dẫn-chạy-crawler-phase-1)
11. [Mô tả các CLI arguments](#11-mô-tả-các-cli-arguments)
12. [Các ví dụ chạy thực tế](#12-các-ví-dụ-chạy-thực-tế)
13. [Cấu trúc thư mục dữ liệu đầu ra](#13-cấu-trúc-thư-mục-dữ-liệu-đầu-ra)
14. [Mô tả dataset Properties (Dữ liệu BĐS thô)](#14-mô-tả-dataset-properties-dữ-liệu-bđs-thô)
15. [Mô tả dataset Amenities (Dữ liệu tiện ích thô)](#15-mô-tả-dataset-amenities-dữ-liệu-tiện-ích-thô)
16. [Quan hệ giữa Properties và Amenities](#16-quan-hệ-giữa-properties-và-amenities)
17. [Ví dụ dữ liệu thô](#17-ví-dụ-dữ-liệu-thô)
18. [Logging / output khi chạy script](#18-logging--output-khi-chạy-script)
19. [Các lưu ý khi sử dụng crawler](#19-các-lưu-ý-khi-sử-dụng-crawler)
20. [Tiền xử lý & Tổng hợp Dữ liệu (Phase 2)](#20-tiền-xử-lý--tổng-hợp-dữ-liệu-phase-2)
21. [Mô hình Dự đoán Giá BĐS - XGBoost (Phase 3)](#21-mô-hình-dự-đoán-giá-bđs---xgboost-phase-3)
22. [Mô hình Giải thích Tác động Đặc trưng - SHAP (Phase 3)](#22-mô-hình-giải-thích-tác-động-đặc-trưng---shap-phase-3)
23. [Xuất Báo cáo Tương tác HTML (Phase 4)](#23-xuất-báo-cáo-tương-tác-html-phase-4)
24. [Ứng dụng Web Demo bằng Streamlit (Phase 4)](#24-ứng-dụng-web-demo-bằng-streamlit-phase-4)
25. [Các lưu ý khi vận hành Model, Report & Streamlit App](#25-các-lưu-ý-khi-vận-hành-model-report--streamlit-app)
26. [Định hướng phát triển tiếp theo (Future Work)](#26-định-hướng-phát-triển-tiếp-theo-future-work)

---

## 1. Giới thiệu dự án tổng thể

Dự án **Real Estate Amenities & Price Analysis** hướng tới việc trả lời câu hỏi cốt lõi: *"Các tiện ích xung quanh (trường học, chợ, siêu thị, bệnh viện, công viên, trung tâm thương mại...) và khoảng cách đến chúng ảnh hưởng như thế nào đến đơn giá và tổng giá của bất động sản?"*

Để giải quyết bài toán này, dự án được xây dựng theo kiến trúc nhiều giai đoạn nối tiếp nhau: từ đường ống tự động hóa thu thập dữ liệu thô trên Moso.vn (**Phase 1**), đến quy trình làm sạch, lọc khu vực TP.HCM và trích xuất đặc trưng tiện ích (**Phase 2**), huấn luyện mô hình học máy **XGBoost** để dự đoán đơn giá kết hợp mô hình giải thích **SHAP** để định lượng mức đóng góp của từng đặc trưng (**Phase 3**), và cuối cùng là xuất báo cáo tương tác HTML cùng ứng dụng web **Streamlit** phục vụ trực quan hóa và demo cho người dùng (**Phase 4**).

---

## 2. Mục tiêu và Lộ trình dự án

Dự án được thiết kế và triển khai theo lộ trình 4 giai đoạn chính:

```mermaid
flowchart LR
    P1["Giai đoạn 1: Thu thập Dữ liệu Thô\n(Đã hoàn thành)"] --> P2["Giai đoạn 2: Tiền xử lý & Tổng hợp Đặc trưng\n(Đã hoàn thành)"]
    P2 --> P3["Giai đoạn 3: Mô hình Dự đoán XGBoost & Giải thích SHAP\n(Đã hoàn thành)"]
    P3 --> P4["Giai đoạn 4: Báo cáo HTML & Streamlit Demo\n(Đã hoàn thành)"]
```

* **Giai đoạn 1: Thu thập Dữ liệu Thô (`src/crawlers/moso/`):**
  * Crawl tự động dữ liệu BĐS theo 4 nhóm loại hình: **Nhà hẻm**, **Căn hộ chung cư**, **Đất**, **Nhà mặt tiền**.
  * Bóc tách toàn bộ danh sách các tiện ích xung quanh từng BĐS (loại tiện ích, tên, khoảng cách).
  * Lưu trữ chuẩn hóa thành 2 tập dữ liệu thô độc lập (`Properties` và `Amenities`) liên kết qua mã định danh `Ma_BDS`.
* **Giai đoạn 2: Làm sạch, Lọc khu vực & Trích xuất Đặc trưng (`src/processer/`):**
  * Chuẩn hóa tên cột, tính diện tích (`area`), xử lý giá trị thiếu (`bedrooms`, `bathrooms`, `floors`) và tổng hợp 24 đặc trưng tiện ích (`dist_min_*`, `dist_median_*`, `count_*_1km`, `count_*_2km`).
  * Lọc chính xác dữ liệu BĐS tại TP.HCM (`data/process/hcm.csv`) và tách mẫu dữ liệu thử nghiệm (`data/process/input.csv`).
* **Giai đoạn 3: Mô hình hóa Giá BĐS & Giải thích Tác động (`src/report/model.py`):**
  * Huấn luyện mô hình **XGBoost Regressor** dự đoán đơn giá theo thang logarit (`log1p(price_per_m2_millions)`) với biến đổi `log_area` và lưu trọng số vào `xgb_model.json`.
  * Xây dựng mô hình giải thích **SHAP (`TreeExplainer`)** để phân rã mức độ ảnh hưởng của từng tiện ích ngoại tại và thuộc tính nội tại lên kết quả dự đoán của mô hình XGBoost.
* **Giai đoạn 4: Trực quan hóa Báo cáo & Demo Ứng dụng (`src/report/export_report.py`, `src/report/app.py`):**
  * Xuất báo cáo HTML tương tác (`dashboard_report.html`) kết hợp biểu đồ Global SHAP và SHAP Waterfall bằng Plotly.
  * Xây dựng ứng dụng web **Streamlit** cho phép tải file CSV bất kỳ để dự đoán đơn giá và xem biểu đồ thác nước giải thích chi tiết từng căn nhà.

---

## 3. Phạm vi Dự án & Tính năng chính

### 🔹 Giai đoạn 1: Thu thập Dữ liệu Thô (Crawler)
* **Crawl đa dạng loại hình BĐS:** Cho phép cào linh hoạt từng loại hình (`alley`, `apartment`, `land`, `street`) hoặc cào tất cả (`all`).
* **Trích xuất thuộc tính chi tiết:** Tự động thu thập giá rao bán, đơn giá $/m^2$, kích thước (ngang, dài), số phòng ngủ, phòng tắm, số tầng, pháp lý, nội thất...
* **Tự động liên kết tiện ích lân cận:** Thu thập danh sách các điểm tiện ích lân cận và khoảng cách ghi nhận tương ứng với từng BĐS.
* **Chuẩn hóa giá trị số thô:** Parse đơn vị tiền tệ (triệu/tỷ VNĐ) và khoảng cách ($m/km$) về dạng số thực (`Float`) ngay ở bước cào thô.
* **Đóng gói xuất file an toàn:** Xuất kết quả CSV đính kèm timestamp (`YYYYMMDD_HHMMSS`) để không đè dữ liệu các lần cào trước.
* **Quản lý môi trường & dependencies chuẩn mực:** Sử dụng `uv` giúp khởi tạo virtual environment và quản lý package cực kỳ nhanh chóng.

### 🔹 Giai đoạn 2 - 4: Tiền xử lý, Mô hình hóa & Demo
* **Tổng hợp đặc trưng không gian tiện ích:** Biến đổi danh sách tiện ích thô thành khoảng cách gần nhất (`dist_min`), trung vị khoảng cách (`dist_median`) và mật độ tiện ích trong bán kính `1km` / `2km` cho 6 nhóm tiện ích (`hospital`, `mall`, `market`, `park`, `school`, `supermarket`).
* **Mô hình dự đoán giá XGBoost:** Học trên 29 đặc trưng kết hợp kỹ thuật `log_area` và chuẩn hóa mục tiêu `log1p`, hỗ trợ biến phân loại (`enable_categorical=True`) và tái sử dụng nhanh qua file `xgb_model.json`.
* **Giải thích mô hình bằng SHAP:** Định lượng tầm quan trọng toàn cục (Global SHAP) và phân rã tác động từng thuộc tính cho từng căn BĐS riêng lẻ (Local SHAP Waterfall) quy đổi ra triệu VNĐ/$m^2$.
* **Xuất báo cáo & Web Demo Streamlit:** Hỗ trợ xuất báo cáo tĩnh tương tác (`dashboard_report.html`) và giao diện web tải file CSV dự đoán trực tiếp (`app.py`).

---

## 4. Cấu trúc project

```text
real-estate-amenities-price-analysis/
├── data/
│   ├── raw/                             # Dữ liệu thô cào về từ Phase 1
│   │   ├── properties/                  # Tập dữ liệu thuộc tính BĐS thô
│   │   └── amenities/                   # Tập dữ liệu tiện ích thô
│   ├── process/                         # Dữ liệu đã tiền xử lý & tổng hợp (Phase 2)
│   │   ├── properties/                  # Dữ liệu BĐS trung gian theo loại hình
│   │   ├── merge_properties_data.csv    # Dữ liệu BĐS đã hợp nhất 4 loại hình
│   │   ├── merged_amenities_data.csv    # Đặc trưng tiện ích tổng hợp theo Ma_BDS
│   │   ├── final_dataset_for_model.csv  # Dữ liệu tổng hợp trước khi lọc TP.HCM
│   │   ├── hcm.csv                      # Dữ liệu BĐS TP.HCM dùng để train/test model
│   │   └── input.csv                    # File CSV mẫu để test ứng dụng Streamlit
│   └── sample/                          # Thư mục chứa dữ liệu mẫu tham chiếu
│       ├── properties/                  # Sample BĐS (alley_house, apartment, land, street_house)
│       └── amenities/                   # Sample tiện ích (alley_house, apartment, land, street_house)
├── src/
│   ├── crawlers/
│   │   └── moso/
│   │       ├── __init__.py
│   │       └── run_crawler.py           # Code thực thi chính của Phase 1 (Crawl dữ liệu thô)
│   ├── processer/                       # Các notebook tiền xử lý & feature engineering (Phase 2)
│   │   ├── merge_properties_data.ipynb  # Làm sạch và gộp 4 tập dữ liệu BĐS
│   │   ├── merge_amenities_data.ipynb   # Tính dist_min, dist_median, count 1km/2km
│   │   ├── merge_data.ipynb             # Ghép bảng Properties & Amenities thành dataset hoàn chỉnh
│   │   └── hcm.ipynb                    # Lọc khu vực TP.HCM, chuẩn hóa diện tích và tách input mẫu
│   ├── report/                          # Mô hình dự đoán, giải thích SHAP & Demo (Phase 3 - 4)
│   │   ├── model.py                     # Pipeline huấn luyện/nạp XGBoost & SHAP TreeExplainer
│   │   ├── xgb_model.json               # Trọng số mô hình XGBoost đã huấn luyện sẵn
│   │   ├── export_report.py             # Script xuất báo cáo Plotly HTML (Global SHAP + Waterfall)
│   │   ├── dashboard_report.html        # Báo cáo HTML tương tác được xuất sẵn
│   │   └── app.py                       # Ứng dụng Web Streamlit dự đoán & giải thích định giá BĐS
│   └── visual/                          # Thư mục dành cho trực quan hóa bổ sung
├── .python-version                      # Khai báo phiên bản Python dự án
├── .gitignore                           # Cấu hình Git ignore
├── pyproject.toml                       # Cấu hình dự án & dependencies (dùng uv)
├── uv.lock                              # Lockfile của uv
└── README.md                            # Tài liệu hướng dẫn dự án
```

---

## 5. Yêu cầu môi trường

* **Hệ điều hành:** Linux, macOS, hoặc Windows.
* **Python:** `>= 3.12`
* **Package Manager:** `uv` (Fast Python package installer).

---

## 6. Hướng dẫn cài đặt `uv`

`uv` là trình quản lý gói và môi trường Python tốc độ cao. Cài đặt bằng các lệnh sau:

### Trên Linux / macOS
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Trên Windows (PowerShell)
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Kiểm tra phiên bản `uv`:
```bash
uv --version
```

---

## 7. Hướng dẫn thiết lập môi trường bằng `uv`

1. **Clone repository:**
   ```bash
   git clone https://github.com/TruongHaiTrieu/real-estate-amenities-price-analysis.git
   cd real-estate-amenities-price-analysis
   ```

2. **Khởi tạo Virtual Environment:**
   ```bash
   uv venv
   ```
   *Môi trường ảo sẽ được tạo tự động tại `.venv`.*

3. **Kích hoạt môi trường (tùy chọn):**
   * Linux/macOS: `source .venv/bin/activate`
   * Windows: `.venv\Scripts\activate`

---

## 8. Hướng dẫn cài đặt dependencies bằng `uv`

Cài đặt toàn bộ thư viện cần thiết cho cả quá trình thu thập dữ liệu, xử lý dữ liệu, huấn luyện mô hình, giải thích SHAP và chạy ứng dụng Streamlit bằng cách chạy:

```bash
uv sync
```

Các thư viện chính được khai báo trong `pyproject.toml` bao gồm:
* **Thu thập & Xử lý dữ liệu:** `requests`, `bs4`, `aiohttp`, `pandas`, `numpy`, `geopy`, `dotenv`.
* **Mô hình hóa & Giải thích:** `xgboost`, `shap` (kèm `scikit-learn` cho chia tập và đánh giá mô hình).
* **Trực quan hóa & Demo App:** `plotly`, `matplotlib`, `seaborn`, `streamlit`.

---

## 9. Hướng dẫn thêm / xóa thư viện bằng `uv`

### Thêm gói phụ thuộc:
```bash
uv add <package_name>
```

### Xóa gói phụ thuộc:
```bash
uv remove <package_name>
```

---

## 10. Hướng dẫn chạy crawler (Phase 1)

Chạy script cào dữ liệu thô Phase 1 thông qua lệnh `uv run`:

```bash
uv run src/crawlers/moso/run_crawler.py [arguments]
```

---

## 11. Mô tả các CLI arguments

Script `run_crawler.py` ở Phase 1 tiếp nhận các tham số sau:

| Argument | Short | Kiểu | Mặc định | Mô tả |
| :--- | :--- | :--- | :--- | :--- |
| `--category` | `-c` | `str` | `all` | Phân loại BĐS cần cào:<br>- `alley`: Nhà hẻm<br>- `apartment`: Căn hộ chung cư<br>- `land`: Đất<br>- `street`: Nhà mặt tiền<br>- `all`: Cào cả 4 loại |
| `--pages` | `-p` | `int` | `None` (mặc định 10) | Số lượng trang tìm kiếm tối đa cần cào mỗi loại |
| `--output` | `-o` | `str` | `data` | Thư mục lưu dữ liệu thô đầu ra |

---

## 12. Các ví dụ chạy thực tế

### 1. Thu thập dữ liệu thô cho toàn bộ 4 loại hình BĐS:
```bash
uv run src/crawlers/moso/run_crawler.py
```

### 2. Thu thập riêng dữ liệu Căn hộ chung cư (5 trang):
```bash
uv run src/crawlers/moso/run_crawler.py -c apartment -p 5
```

### 3. Thu thập dữ liệu Nhà hẻm (2 trang) và lưu vào thư mục `data/raw`:
```bash
uv run src/crawlers/moso/run_crawler.py -c alley -p 2 -o data/raw
```

---

## 13. Cấu trúc thư mục dữ liệu đầu ra

Kết quả của Phase 1 được phân chia thành 2 thư mục con dưới thư mục đầu ra:

```text
data/
├── properties/
│   ├── alley_houses_YYYYMMDD_HHMMSS.csv
│   ├── apartments_YYYYMMDD_HHMMSS.csv
│   ├── land_YYYYMMDD_HHMMSS.csv
│   └── street_houses_YYYYMMDD_HHMMSS.csv
└── amenities/
    ├── alley_house_YYYYMMDD_HHMMSS.csv
    ├── apartment_YYYYMMDD_HHMMSS.csv
    ├── land_YYYYMMDD_HHMMSS.csv
    └── street_houses_YYYYMMDD_HHMMSS.csv
```

---

## 14. Mô tả dataset Properties (Dữ liệu BĐS thô)

Dữ liệu thô của các thuộc tính BĐS được cào về bao gồm các trường chính:

| Tên cột | Kiểu dữ liệu | Mô tả | Phạm vi áp dụng |
| :--- | :--- | :--- | :--- |
| `Ma_BDS` | `String` | Mã định danh BĐS trên Moso.vn | Tất cả |
| `Dia_chi` | `String` | Chuỗi địa chỉ thô niêm yết | Tất cả |
| `Tong_gia (trieu)` | `Float` | Tổng giá bán đã quy đổi về triệu VNĐ | Tất cả |
| `Tien_m2 (trieu/m2)` | `Float` | Đơn giá $/m^2$ quy đổi về triệu VNĐ/$m^2$ | Tất cả |
| `Loại hình` | `String` | Nhóm loại hình bất động sản | Tất cả |
| `Chiều ngang` | `String` | Chiều rộng mặt tiền (m) | Nhà hẻm, Đất, Nhà mặt tiền |
| `Chiều dài` | `String` | Chiều sâu thửa đất/nhà (m) | Nhà hẻm, Đất, Nhà mặt tiền |
| `Hướng cửa chính` | `String` | Hướng cửa chính | Nhà hẻm, Đất, Nhà mặt tiền |
| `Hướng ban công` | `String` | Hướng ban công | Căn hộ chung cư |
| `Số phòng ngủ` | `Float` | Số lượng phòng ngủ | Nhà hẻm, Chung cư, Nhà mặt tiền |
| `Số phòng tắm` | `Float` | Số lượng phòng tắm/toilet | Nhà hẻm, Chung cư, Nhà mặt tiền |
| `Số tầng` | `Float` | Số tầng | Nhà hẻm, Nhà mặt tiền |
| `Diện tích đất công nhận`| `String` | Diện tích đất công nhận ($m^2$) | Nhà hẻm, Nhà mặt tiền |
| `Diện tích tim tường` | `String` | Diện tích tim tường ($m^2$) | Căn hộ chung cư |
| `Diện tích sử dụng` | `String` | Diện tích sử dụng ($m^2$) | Nhà hẻm, Chung cư, Nhà mặt tiền |
| `Đường trước nhà` | `String` | Độ rộng đường/hẻm trước nhà (m) | Nhà hẻm, Nhà mặt tiền |
| `Nội thất` | `String` | Tình trạng nội thất | Nhà hẻm, Chung cư, Nhà mặt tiền |
| `Tên dự án / tòa nhà` | `String` | Tên chung cư/dự án | Căn hộ chung cư |
| `Địa chỉ chi tiết` | `String` | Chi tiết số căn, tầng, block | Căn hộ chung cư |
| `Giấy tờ pháp lý` | `String` | Tình trạng sổ hồng/đỏ | Nhà hẻm, Nhà mặt tiền |

---

## 15. Mô tả dataset Amenities (Dữ liệu tiện ích thô)

Dữ liệu thô về các tiện ích xung quanh BĐS:

| Tên cột | Kiểu dữ liệu | Mô tả | Ví dụ |
| :--- | :--- | :--- | :--- |
| `Ma_BDS` | `String` | Mã định danh BĐS (Khóa ngoại liên kết với `Properties`) | `SA27D5` |
| `Loai_tien_ich` | `String` | Phân loại tiện ích (chợ, trường học, bệnh viện, siêu thị...) | `trường học` |
| `Ten_tien_ich` | `String` | Tên điểm tiện ích ghi nhận | `Trường THPT Hiệp Bình` |
| `Khoảng cách` | `Float` | Khoảng cách từ BĐS đến tiện ích (đơn vị: mét $m$) | `172.0` |

---

## 16. Quan hệ giữa Properties và Amenities

Hai tập dữ liệu thô liên kết với nhau theo mối quan hệ **Một - Nhiều ($1 - N$)** qua khóa `Ma_BDS`:

```mermaid
erDiagram
    PROPERTIES ||--o{ AMENITIES : "Ma_BDS"
    PROPERTIES {
        string Ma_BDS PK
        string Dia_chi
        float Tong_gia_trieu
        float Tien_m2_trieu_m2
        string Loai_hinh
    }
    AMENITIES {
        string Ma_BDS FK
        string Loai_tien_ich
        string Ten_tien_ich
        float Khoang_cach_m
    }
```

---

## 17. Ví dụ dữ liệu thô

### Mẫu dữ liệu BĐS thô (`alley_houses.csv`):

| Ma_BDS | Dia_chi | Tong_gia (trieu) | Tien_m2 (trieu/m2) | Loại hình | Chiều ngang | Chiều dài | Hướng cửa chính | Số phòng ngủ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `SA27D5` | 60/15/16A số 2, P.Hiệp Bình Phước, TP.Thủ Đức | 5600000.0 | 76.19 | Nhà hẻm | 4m | 21.24m | Tây Bắc | 2.0 |
| `21JNPZ` | 217 Võ Thị Sáu, Đông Hòa, Dĩ An | 6950000.0 | 96.52 | Nhà hẻm | 4m | | | 4.0 |

### Mẫu dữ liệu tiện ích thô (`alley_house.csv`):

| Ma_BDS | Loai_tien_ich | Ten_tien_ich | Khoảng cách |
| :--- | :--- | :--- | :--- |
| `SA27D5` | chợ | Chợ Hiệp Bình Phước | 1800.0 |
| `SA27D5` | trường học | Trường Trung học phổ thông Hiệp Bình | 172.0 |
| `SA27D5` | bệnh viện | Bệnh viện Đại học Quốc tế Hồng Bàng | 1400.0 |
| `SA27D5` | siêu thị | Co.op Food KDC Thanh Niên | 37.0 |

---

## 18. Logging / output khi chạy script

Quá trình thu thập dữ liệu thô được ghi nhận nhật ký (log) theo thời gian thực trên console:

```text
2026-09-16 20:10:00 [INFO] === Starting data scraping: alley (Total pages:: 10) ===
2026-09-16 20:10:01 [INFO] [alley] Scraping page 1/10
2026-09-16 20:10:05 [INFO] [alley] Scraping page 2/10
...
2026-09-16 20:10:25 [INFO] Saved 20 properties to: .../data/properties/alley_houses_20260916_201000.csv
2026-09-16 20:10:25 [INFO] Saved 145 amenities to: .../data/amenities/alley_house_20260916_201000.csv
2026-09-16 20:10:25 [INFO] Completed alley! Collected a total of 20 properties.
```

---

## 19. Các lưu ý khi sử dụng crawler

> [!WARNING] **Rate Limit & Truy cập trang web:**
> Do đây là bước cào dữ liệu thô trực tiếp từ website Moso.vn, khuyến nghị không cài đặt số trang quá lớn trong một lần chạy để tránh bị chặn IP hoặc giới hạn truy cập.

> [!NOTE] **Cấu trúc HTML phụ thuộc:**
> Parser sử dụng các HTML class đặc thù của Moso.vn. Nếu nền tảng thay đổi giao diện, script cào thô ở Phase 1 cần được điều chỉnh các selector tương ứng.

> [!IMPORTANT] **Phạm vi địa lý dữ liệu thô:**
> Dữ liệu thô cào về có thể chứa một số BĐS ở khu vực lân cận TP.HCM. Việc lọc chính xác BĐS thuộc TP.HCM sẽ được thực hiện ở Phase 2 (Preprocessing).

---

## 20. Tiền xử lý & Tổng hợp Dữ liệu (Phase 2)

Sau khi thu thập dữ liệu thô ở Phase 1, các notebook trong `src/processer/` chịu trách nhiệm làm sạch, tổng hợp đặc trưng tiện ích và lọc phạm vi TP.HCM:

1. **`src/processer/merge_properties_data.ipynb`:**
   * Đọc 4 tập dữ liệu BĐS thô (`alley_houses.csv`, `apartment.csv`, `land.csv`, `street_house.csv`), chuẩn hóa tên cột về tiếng Anh (`id`, `address`, `total_price_millions`, `price_per_m2_millions`, `property_type`, `bedrooms`, `bathrooms`, `floors`) và gắn nhãn `property_type` (`alley`, `apartment`, `land`, `street`).
   * Tính diện tích `area = round(total_price_millions / price_per_m2_millions, 2)`.
   * Điền giá trị thiếu cho `floors`, `bedrooms`, `bathrooms` dựa trên trung bình/mode các BĐS lân cận có diện tích trong khoảng `±5 m²` hoặc trung vị theo nhóm (riêng `land` giữ nguyên `NaN` cho các trường phòng/tầng).
   * Xuất file `data/process/merge_properties_data.csv` (**5,842** bản ghi).

2. **`src/processer/merge_amenities_data.ipynb`:**
   * Chuẩn hóa 6 nhóm tiện ích tiếng Việt sang tiếng Anh (`bệnh viện` → `hospital`, `chợ` → `market`, `công viên` → `park`, `siêu thị` → `supermarket`, `trung tâm thương mại` → `mall`, `trường học` → `school`).
   * Gom nhóm theo `Ma_BDS` để trích xuất **24 đặc trưng không gian**:
     * `dist_min_<type>`: Khoảng cách ngắn nhất tới từng loại tiện ích (mét).
     * `dist_median_<type>`: Khoảng cách trung vị tới từng loại tiện ích (mét).
     * `count_<type>_1km`: Số lượng tiện ích trong bán kính $\le 1\text{ km}$.
     * `count_<type>_2km`: Số lượng tiện ích trong bán kính $\le 2\text{ km}$.
   * Điền `0` cho các cột mật độ (`count_*`) bị thiếu và `10000.0` (mét) cho các cột khoảng cách (`dist_*`) bị thiếu.
   * Xuất file `data/process/merged_amenities_data.csv` (**5,256** bản ghi, **25** cột).

3. **`src/processer/merge_data.ipynb`:**
   * Ghép bảng `merge_properties_data.csv` (`id`) với `merged_amenities_data.csv` (`Ma_BDS`) bằng phép nối trái (`left join`), loại bỏ cột dư `floats` và xuất `data/process/final_dataset_for_model.csv` (**5,842** bản ghi, **34** cột).

4. **`src/processer/hcm.ipynb`:**
   * Lọc các BĐS có địa chỉ chứa `"TP.HCM"`, quy đổi lại cột `area` về đúng đơn vị $m^2$ (`area / 1000` do ở bước cào đơn vị tỷ VNĐ được quy đổi nhân `1,000,000`).
   * Lưu **3,272** mẫu BĐS TP.HCM vào `data/process/hcm.csv` để huấn luyện mô hình và tách 2 mẫu cuối để phục vụ kiểm thử nhanh (`data/process/input.csv`).

---

## 21. Mô hình Dự đoán Giá BĐS - XGBoost (Phase 3)

Module `src/report/model.py` đóng vai trò **Model Engine** cho mô hình dự đoán giá đầu tiên dựa trên thuật toán **XGBoost (`xgb.XGBRegressor`)**.

### Quy trình xử lý & Feature Engineering trong `train_and_get_pipeline()`
* **Làm sạch an toàn:** Loại bỏ các bản ghi có `area` vô hạn (`inf`) hoặc $\le 0$, lọc `price_per_m2_millions > 0`, và giữ các nhóm `property_type` có tối thiểu 2 mẫu để đảm bảo phân tầng. Sau khi làm sạch từ `hcm.csv`, tập dữ liệu còn **3,264 mẫu** (Train: **2,774** mẫu | Test: **490** mẫu, tỷ lệ `85% / 15%` phân tầng theo `property_type`, `random_state=42`).
* **Điền giá trị thiếu:** `count_*` điền `0`, `dist_*` điền `10000.0`.
* **Biến đổi đặc trưng & mục tiêu:**
  * Tạo đặc trưng `log_area = np.log1p(area)` và loại bỏ `area` gốc để tránh đa cộng tuyến.
  * Loại bỏ các cột định danh và nhãn (`id`, `address`, `Ma_BDS`, `total_price_millions`, `price_per_m2_millions`, `area`), thu được **29 features** đầu vào (`property_type`, `bedrooms`, `bathrooms`, `floors`, `log_area` cùng 24 đặc trưng tiện ích).
  * Biến mục tiêu khi huấn luyện là `y = np.log1p(price_per_m2_millions)`, sau đó quy đổi lại đơn giá thực tế bằng `np.expm1(...)` khi đánh giá và dự đoán.

### Cấu hình Hyperparameters
```python
xgb.XGBRegressor(
    n_estimators=400,
    learning_rate=0.03,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_alpha=0.5,
    reg_lambda=1.5,
    tree_method="hist",
    enable_categorical=True,
    random_state=42,
)
```

### Kết quả đánh giá trên tập Test (490 mẫu)
| Chỉ số đánh giá | Giá trị ghi nhận | Ý nghĩa |
| :--- | :--- | :--- |
| **$R^2$ Score (Log-scale)** | `0.8834` | Độ phù hợp của mô hình trên thang logarit |
| **$R^2$ Score (Thực tế)** | `0.7320` | Giải thích được **73.20%** biến động đơn giá thực tế |
| **MAE** | `32.76 triệu VNĐ/m²` | Sai số tuyệt đối trung bình trên đơn giá thực tế |
| **RMSE** | `62.86 triệu VNĐ/m²` | Căn bậc hai sai số bình phương trung bình |

### Huấn luyện và lưu mô hình
```bash
cd src/report
uv run python model.py
```
Script sẽ huấn luyện pipeline trên `data/process/hcm.csv`, in kết quả đánh giá và lưu mô hình thành `src/report/xgb_model.json`. Các module khác sử dụng hàm `load_model_and_explainer()` để nạp nhanh mô hình đã lưu (hoặc tự động train lại nếu chưa có `xgb_model.json`).

---

## 22. Mô hình Giải thích Tác động Đặc trưng - SHAP (Phase 3)

Bên cạnh mô hình dự đoán giá XGBoost, hệ thống sử dụng **SHAP (`shap.TreeExplainer`)** làm mô hình giải thích thứ hai nhằm định lượng mức độ ảnh hưởng của từng feature (nội tại lẫn tiện ích xung quanh) lên dự đoán của mô hình XGBoost:

* **Giải thích Toàn cục (Global Feature Importance):**
  * Tính giá trị tuyệt đối trung bình $\text{mean}(|\text{SHAP}|)$ trên tập Test cho toàn bộ 29 đặc trưng.
  * Phân nhóm các đặc trưng thành 3 loại để trực quan hóa:
    1. **Thuộc tính Nội tại:** `log_area`, `bedrooms`, `bathrooms`, `floors`, `property_type`.
    2. **Khoảng cách Tiện ích:** `dist_min_*`, `dist_median_*`.
    3. **Mật độ Tiện ích (1-2km):** `count_*_1km`, `count_*_2km`.
* **Giải thích Cục bộ cho từng BĐS (Local SHAP Waterfall):**
  * Khởi tạo giá trị nền (Baseline): `base_price = np.expm1(base_value)` (đơn giá trung bình kỳ vọng).
  * Lấy Top 8 đặc trưng có độ lớn $|\text{SHAP}|$ cao nhất cho căn BĐS đang xét.
  * Quy đổi mức đóng góp từ log-scale sang đơn vị **Triệu VNĐ/$m^2$** theo xấp xỉ tuyến tính cục bộ `Contribution_Million_VND = SHAP_val * base_price`, giúp thể hiện trực quan feature nào kéo giá tăng (`+`) hoặc giảm (`-`) so với mặt bằng chung.

---

## 23. Xuất Báo cáo Tương tác HTML (Phase 4)

Script `src/report/export_report.py` tích hợp mô hình XGBoost pre-trained (`xgb_model.json`), SHAP `TreeExplainer` và **Plotly** để xuất một trang báo cáo HTML độc lập (`src/report/dashboard_report.html`) gồm 2 biểu đồ:

1. **Biểu đồ 1 — Global SHAP Bar Chart:** Xếp hạng tầm quan trọng toàn cục của tất cả 29 đặc trưng, phân màu theo 3 nhóm (*Thuộc tính Nội tại*, *Khoảng cách Tiện ích*, *Mật độ Tiện ích (1-2km)*).
2. **Biểu đồ 2 — SHAP Waterfall Chart:** Phân rã chi tiết Top 8 yếu tố ảnh hưởng (kèm giá trị thực tế như khoảng cách `m`, số tiện ích, số phòng...) lên định giá của một căn nhà mẫu trong tập Test.

### Cách chạy xuất báo cáo HTML
```bash
cd src/report
uv run python export_report.py
```
Kết quả đầu ra được lưu tại `src/report/dashboard_report.html`, có thể mở trực tiếp bằng trình duyệt web bất kỳ.

[dashboard_report](https://truonghaitrieu.github.io/real-estate-amenities-price-analysis/)

---

## 24. Ứng dụng Web Demo bằng Streamlit (Phase 4)

File `src/report/app.py` cung cấp giao diện web trực quan bằng **Streamlit** để người dùng cuối thử nghiệm dự đoán giá và xem giải thích SHAP cho dữ liệu BĐS mới:

### Các tính năng chính của ứng dụng
1. **Nạp Engine có cache (`@st.cache_resource`):** Tự động load mô hình `xgb_model.json` và `shap.TreeExplainer` một lần duy nhất giúp phản hồi nhanh.
2. **Upload file CSV BĐS cần định giá:** Người dùng tải lên file `.csv` (có thể dùng thử ngay file mẫu `data/process/input.csv`).
3. **Tiền xử lý & Căn chỉnh cột tự động:**
   * Tự động loại bỏ cột `Unnamed: 0` (nếu có).
   * Tự tính `log_area = np.log1p(area)` từ cột `area`.
   * Tự điền giá trị thiếu (`count_*` → `0`, `dist_*` → `10000.0`) và căn chỉnh chính xác thứ tự 29 cột theo `model.get_booster().feature_names` (điền `0.0` cho các cột đặc trưng bị thiếu).
4. **Bảng Dự đoán Đơn giá BĐS:** Hiển thị `address`, `property_type`, `area` cùng cột `Giá Dự Đoán (Triệu VNĐ/m²)` đã quy đổi từ log-scale bằng `np.expm1`.
5. **Giải thích Thác nước (SHAP Waterfall) theo từng căn:** Cho phép chọn từng căn nhà qua `st.selectbox` để hiển thị biểu đồ Plotly Waterfall tương tác phân tích Top 8 thuộc tính tác động mạnh nhất lên đơn giá dự đoán của căn nhà đó.

### Cách khởi chạy ứng dụng Streamlit
```bash
cd src/report
uv run streamlit run app.py
```
Sau khi chạy, mở trình duyệt tại địa chỉ hiển thị trên terminal (mặc định là `http://localhost:8501`) và tải lên file `data/process/input.csv` để xem demo.

---

## 25. Các lưu ý khi vận hành Model, Report & Streamlit App

> [!IMPORTANT] **Thư mục làm việc (Working Directory):**
> Trong `src/report/model.py`, đường dẫn `MODEL_PATH = "xgb_model.json"` và `data_path = Path.cwd().parents[1] / "data/process/hcm.csv"` được thiết lập tương đối theo thư mục `src/report/`. Vì vậy, hãy luôn `cd src/report` trước khi chạy `model.py`, `export_report.py` hoặc `streamlit run app.py`.

> [!NOTE] **Định dạng file CSV đầu vào cho Streamlit App (`app.py`):**
> * File CSV upload nên có cấu trúc cột tương đồng với `data/process/hcm.csv` hoặc `data/process/input.csv` (trong đó `area` tính theo đơn vị $m^2$, `dist_*` tính theo mét và `property_type` thuộc nhóm `alley`, `apartment`, `land`, `street`).
> * Nếu file CSV thiếu một số cột đặc trưng, `app.py` sẽ tự động điền `0.0` (hoặc `10000.0` với `dist_*` có giá trị `NaN`) để đảm bảo khớp schema đầu vào của XGBoost.

> [!TIP] **Biến môi trường Matplotlib trong môi trường hạn chế quyền ghi:**
> Khi chạy lần đầu trên môi trường không có quyền ghi vào `~/.config/matplotlib`, có thể xuất hiện cảnh báo cache của Matplotlib (không ảnh hưởng đến kết quả chạy). Có thể đặt `MPLCONFIGDIR=/tmp/matplotlib` nếu cần tăng tốc khởi động.

---

## 26. Định hướng phát triển tiếp theo (Future Work)

Sau khi đã hoàn thành pipeline từ thu thập dữ liệu, tiền xử lý, mô hình dự đoán XGBoost, giải thích SHAP đến demo Streamlit, các hướng mở rộng tiếp theo cho dự án bao gồm:

* **Geocoding & Đặc trưng không gian nâng cao:**
  * Chuyển đổi chuỗi địa chỉ thành tọa độ địa lý ($Latitude, Longitude$) để tính khoảng cách đường chim bay đến trung tâm (Nhà thờ Đức Bà) và phân tách đặc trưng `district` / phường từ địa chỉ.
  * Áp dụng phân cụm không gian (K-Means / DBSCAN) nhằm kiểm soát tốt hơn hiệu ứng vị trí khu vực.
* **Cải tiến Mô hình & Đánh giá:**
  * Thử nghiệm và so sánh thêm các thuật toán khác (LightGBM, CatBoost, Random Forest) kết hợp tinh chỉnh siêu tham số (Hyperparameter Tuning / Cross-Validation).
  * Xử lý các ngoại lệ giá cực trị ở phân khúc nhà mặt tiền và đất nền để giảm chỉ số RMSE.
* **Hoàn thiện Kỹ thuật Phần mềm & Triển khai:**
  * Chuẩn hóa đường dẫn trong `src/report/model.py` bằng `Path(__file__).resolve()` để chạy độc lập không phụ thuộc `cwd`.
  * Bổ sung tính năng nhập thông tin BĐS trực tiếp bằng form trên Streamlit (ngoài upload CSV) và đóng gói triển khai ứng dụng lên Streamlit Community Cloud hoặc Docker.

