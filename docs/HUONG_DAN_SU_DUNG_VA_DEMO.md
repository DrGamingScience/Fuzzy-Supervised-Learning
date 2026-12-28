# Hướng dẫn Sử dụng & Kịch bản Demo Ứng dụng Phân cụm Mờ Bán giám sát

Tài liệu này hướng dẫn nhanh cách khởi chạy, thao tác toàn bộ chức năng trên ứng dụng và 3 kịch bản demo mạch lạc để trình bày trước giảng viên hướng dẫn (Thầy Trần Đình Khang).

---

## 1. Cài đặt và Khởi chạy nhanh

### Khởi chạy 1-click (Windows)
1. Nếu chạy lần đầu trên máy mới, tạo môi trường và cài gói một lần trong PowerShell tại thư mục gốc dự án:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
   ```
2. Bấm đúp file **`run_app.bat`** (hoặc chạy `.\.venv\Scripts\python.exe -m streamlit run app.py`).
3. Mở trình duyệt và truy cập **`http://127.0.0.1:8501`** (chạy hoàn toàn local/offline).
4. Khi cần tắt server, quay lại cửa sổ dòng lệnh và nhấn **`Ctrl + C`**.

### Kiểm tra nhanh toàn bộ kiểm thử trước giờ demo
```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
(Nếu dùng Python hệ thống/Anaconda thay vì `.venv`, thay `.\.venv\Scripts\python.exe` bằng `python`.)

---

## 2. Bản đồ giao diện (thanh bên và 5 tab)

1. **Thanh bên trái (`Thiết lập`):**
   - **Nguồn dữ liệu:** 6 lựa chọn — *Bộ 20 điểm bài báo*, *Iris chuẩn (150×4, 3 lớp)*, *Wine chuẩn (178×13, 3 lớp)*, *Dữ liệu tổng hợp*, *Nhập trực tiếp bảng dữ liệu*, và *Tải file dữ liệu* (`CSV`, `Excel .xlsx`, `TSV/TXT`, `JSON`).
   - **Tiền xử lý đặc trưng:** Giữ nguyên tọa độ gốc / Chuẩn hóa Z-score / Chuẩn hóa Min-Max.
   - **Chế độ:** `Chạy một thuật toán` hoặc `So sánh cả năm`.
   - **Thiết lập nâng cao** sau khi chọn số cụm — `Số cụm C`, `m / M`, `Mức B mặc định` (0 / 0.3 / 0.6), `lambda` (eSFCM), `Preset M′` (4 / 8) hoặc `M′ nhập tay`, `epsilon`, `Giới hạn vòng`.
   - **Khởi tạo:** Tâm demo (với bộ 20 điểm), Ngẫu nhiên theo `Seed`, hoặc `Tự nhập bảng tâm` ($C \times D$).
2. **tab Dữ liệu — Dữ liệu đầu vào:**
   - Biểu đồ 2D (tự chiếu **PCA 2D** hoặc chọn 2 đặc trưng bất kỳ khi $D > 2$).
   - Ô tích **Che nhãn (Blur)** để thể hiện góc nhìn của thuật toán (ẩn nhãn thật).
   - Bảng tọa độ tách riêng nhãn tham chiếu khỏi ma trận $X$.
3. **tab Giám sát — Chỉ dẫn giám sát (`B` / Cụm đích):**
   - Tab con **Tạo từ nhãn thật** (khi dữ liệu có nhãn thật ngoài bộ 20 điểm): chọn `Tỷ lệ tiết lộ (%)`, `Phân tầng đều theo lớp` / `Ngẫu nhiên`, `Giá trị B tiết lộ`, Các thay đổi cập nhật ngay tab **Chỉnh chỉ dẫn**. Để dùng các giá trị mặc định ngay khi mở dữ liệu, bấm **`Áp dụng che nhãn`**. Với sSMC-FCM, tab này tạo cụm đích và M′ được đặt trong Thiết lập nâng cao.
   - Dòng trạng thái cho biết số điểm đã có chỉ dẫn. Trong chế độ ma trận, chọn **Hiện điểm có chỉ dẫn hoặc ID đã chọn** để lọc bảng. Chọn thêm ID chỉ hiện dòng để nhập.
   - Hai kiểu chỉnh sửa: **`Bảng danh sách gọn`** và **`Ma trận độ thuộc N × C (điền trực tiếp U/B)`** (điền thẳng vào các ô `B1..BC`, tự kiểm tra từng ô $\in [0,1]$ và tổng hàng $\le 1$).
4. **Tab Kết quả và Xuất ZIP:**
   - Thanh trượt **`Vòng lặp`** xem lại $U$, tâm cụm ($\times$), điểm giám sát ($\diamond$) và đường hội tụ $J$ ở mọi vòng mà không chạy lại thuật toán.
   - Mục **Mở nhãn thật để đối chiếu (hậu kiểm)**: hiển thị bản đồ *Đoán đúng / Đoán nhầm* và độ tương đồng hậu kiểm sau gióng nhãn Hungarian.
   - Nút **`Tải ZIP của lần chạy đang hiển thị`** xuất đầy đủ `result.json`, `data.csv`, `supervision.csv`, `comparison.csv` và toàn bộ snapshot các vòng.

5. **So sánh** hiển thị bảng và biểu đồ khi chạy cả năm. Với FCM, tập chưa giám sát là toàn bộ dữ liệu. Đối chiếu phạm vi trước khi so sánh ARI và Jaccard.
6. **Hướng dẫn** có nút **Chạy demo 20 điểm**. Lưu ZIP trước vì demo thay cấu hình hiện tại. Kiểm tra U1 của ID 9 và 10 ở vòng cuối xấp xỉ 0.6938, ARI toàn bộ bằng 1.

### Tự đặt mức giám sát cho từng điểm

**Ví dụ mẫu — đặt điểm 9 vào cụm 1 với B = 0.75**

1. Ở thanh bên, chọn **Bộ 20 điểm bài báo → Chạy một thuật toán → sSFCM (m > 1)**. Giữ tâm demo. Chọn preset trước nếu cần, vì đổi preset sẽ thay các dòng đã sửa.
2. Mở **Giám sát → Chỉnh chỉ dẫn → Bảng danh sách gọn**. Tìm dòng ID 9 có sẵn. Nhấp đúp vào ô **B (độ thuộc)**, gõ `0.75` rồi nhấn **Enter**. Bỏ dấu **Bật** ở ID 10 nếu chỉ muốn giám sát điểm 9.

| Bật | ID điểm | Cụm đích | B (độ thuộc) |
| :--- | ---: | ---: | ---: |
| Có | 9 | 1 | 0.75 |
| Không | 10 | 1 | 0.30 |

3. Muốn thêm điểm khác, điền dòng trống cuối bảng, nhập ID và cụm từ 1, điền B rồi bật dòng. Mỗi ID chỉ xuất hiện một lần trong các dòng bật.
4. Bấm **Chạy thuật toán** ở thanh bên. Mở **Kết quả**, xem cột **U1** của ID 9 ở vòng cuối. Giá trị phải **từ 0.75 trở lên** vì B là mức tối thiểu, còn U là kết quả tính được.

#### Một điểm có chỉ dẫn cho nhiều cụm

Chọn **Giám sát → Chỉnh chỉ dẫn → Ma trận độ thuộc N × C**. Chọn **Hiện toàn bộ N điểm** hoặc thêm ID cần sửa trong bộ lọc trước khi nhập. Ví dụ, tại ID 9, đặt **B1 = 0.60** và **B2 = 0.25**, các ô B khác bằng 0. Tổng bằng 0.85, thuật toán phân bổ 0.15 còn lại. Nếu tổng vượt 1, giảm một ô rồi nhấn Enter.

#### Chọn đúng loại chỉ dẫn

- **sSFCM và eSFCM** dùng B từ 0 đến 1. Đặt mọi ô B của một điểm về 0 để bỏ cận dưới.
- **sSMC-FCM** dùng **Cụm đích**. Mở **Thiết lập nâng cao → M′ nhập tay**, chẳng hạn M = 2 và M′ = 8. M′ áp dụng chung cho các điểm có cụm đích. Khi chạy riêng, thuật toán bỏ qua B.
- **So sánh cả năm** dùng cả B và cụm đích. Trong ma trận, nếu bỏ trống cụm đích và có B dương, ứng dụng chọn cụm có B lớn nhất. Xóa cả cụm đích và đưa các ô B về 0 để bỏ toàn bộ chỉ dẫn cho một điểm.
- **FCM** bỏ qua chỉ dẫn. Chọn thuật toán bán giám sát trước khi nhập tay.

**Tránh mất thay đổi.** Thiết lập che nhãn tự động trước khi sửa tay. Đổi thông số ở tab Tạo từ nhãn thật thay bộ chỉ dẫn hiện tại. Giữ nguyên kiểu nhập cho đến khi chạy. Đổi kiểu nhập, khôi phục preset hoặc áp dụng lại che nhãn có thể thay các giá trị vừa nhập.

### Xử lý lỗi thường gặp

- Nếu Windows không nhận lệnh python, kiểm tra cài đặt Python và PATH. Dự án đã chạy với Python 3.13.9.
- Nếu thiếu Streamlit, chạy lại bước cài thư viện trong thư mục có app.py.
- Nếu cổng 8501 đang bận, dừng phiên ứng dụng cũ bằng Ctrl+C.
- Nếu nút chạy bị khóa, kiểm tra tổng từng hàng B (tối đa 1) và bảng tâm.
- Nếu thiếu ARI hoặc Jaccard, kiểm tra cột nhãn và thông báo trong bảng chỉ số.

## 3. Ba kịch bản Demo đề xuất (5–7 phút)

### Kịch bản 1 — Bộ 20 điểm bài báo (2 phút): Giải thích bản chất thuật toán & Nghịch lý Metrics
1. Bên trái chọn **Nguồn dữ liệu:** `Bộ 20 điểm bài báo`, **Chế độ:** `So sánh cả năm`, **Thiết lập nâng cao → Preset B cho ID 9, 10 → cụm 1** `0.6`, **Preset M′:** `8.0`, **Khởi tạo:** `Tâm demo cố định`.
2. Chỉ cho thầy tab Giám sát: chỉ giám sát đúng 2 điểm biên **ID 9 và ID 10** vào Cụm 1.
3. Bấm **`Chạy thuật toán`**.
4. Tại tab Kết quả:
   - Kéo thanh trượt **`Vòng lặp`** từ `0` đến vòng cuối ở `sSMC-FCM` (hoặc `sSFCM m > 1`) để thấy tâm cụm và bảng độ thuộc $U$ cập nhật từng bước ($U_{9,1}$ tăng lên `0.6045` với sSMC-FCM và `0.6938` với sSFCM).
   - Mở tab So sánh và xem bảng **So sánh cùng điều kiện**: FCM không giám sát bị nhầm ID 9–10 (`ARI = 0.6208`), các thuật toán bán giám sát đưa `ARI = 1.0000`, nhưng 4/5 chỉ số hình học nội tại suy giảm (Silhouette, CH, PBM giảm; DB tăng) — minh họa trực tiếp **Nghịch lý Hình học vs Ngữ nghĩa**.
   - Nếu thầy hỏi về `eSFCM`, chỉ dòng cảnh báo trong bảng và có thể thử đổi `lambda` từ `1.0` xuống `0.05` để thấy tâm tiến sát Table V (Endo et al., 2009).

### Kịch bản 2 — Bộ Iris & Che nhãn (2 phút): Trải nghiệm người dùng cuối & Điền ma trận $N \times C$
1. Đổi **Nguồn dữ liệu:** `Iris chuẩn (150 điểm, 4 chiều, 3 lớp)`, giữ nguyên `Giữ nguyên tọa độ gốc`, **Chế độ:** `So sánh cả năm`, **Số cụm C:** `3`, **Preset M′:** `8.0`.
2. Tại tab Dữ liệu: bật/tắt ô **Che nhãn (Blur)** trên biểu đồ **PCA 2D** (`PC1 92.5%`, `PC2 5.3%`) để minh họa việc ẩn nhãn thật khỏi thuật toán.
3. Tại tab Giám sát:
   - Trong **Tạo từ nhãn thật**, chọn `15%`, `Phân tầng đều theo lớp`, `B = 0.6`, bấm **`Áp dụng che nhãn`** (tiết lộ 24/150 điểm, che 126 điểm).
   - Mở **Chỉnh chỉ dẫn** rồi chọn **`Ma trận độ thuộc N × C (điền trực tiếp U/B)`**, sửa thử một ô `B1`/`B2` (hoặc thử nhập tổng hàng $> 1$ để chứng minh hệ thống bắt lỗi và chặn chạy sai).
4. Bấm **`Chạy thuật toán`** → xem biểu đồ PCA 2D, thanh trượt vòng lặp, màn hình **Mở nhãn thật hậu kiểm**, mở tab So sánh để xem hai biểu đồ, rồi quay lại cuối Kết quả để tải ZIP.

### Kịch bản 3 — Nạp dữ liệu ngoài (1 phút): Chứng minh hoạt động trên bộ dữ liệu bất kỳ
1. Đổi **Nguồn dữ liệu:** `Tải file dữ liệu`.
2. Bấm tải file mẫu **`CSV`** hoặc **`Excel (.xlsx)`** ngay trên giao diện rồi kéo-thả lại file đó vào ô upload (hoặc dùng file dữ liệu riêng của bạn).
3. Chọn các cột đặc trưng $X$, chọn cột nhãn thật (nếu có — hệ thống tự chặn chọn trùng với $X$), bật **`Chuẩn hóa Z-score`** nếu các cột chênh lệch thang đo (như Wine), rồi chạy tương tự Kịch bản 2.

---

## 4. Lưu ý quan trọng khi trả lời câu hỏi bảo vệ

- **Về bước tính $U_{ij}$ của sSMC-FCM (Mục 2.2 báo cáo):** Điểm chưa giám sát dùng nghiệm đóng FCM (Công thức 15); điểm giám sát giải hệ KKT (16)–(20) nhưng được đổi biến tương đương đại số sang $q = u_{ik}$ và tọa độ logit $z = \log\frac{q}{1-q}$, tính hoàn toàn trong miền log (`logsumexp`) rồi giải bằng `scipy.optimize.brentq` (`xtol = 1e-12`) để tránh tràn số khi $M'$ lớn và kiểm tra phần dư KKT trực tiếp.
- **Về Accuracy hậu kiểm (Hungarian) vs ARI/Jaccard:** Accuracy được tính sau khi gióng cụm bằng thuật toán Hungarian trên toàn bộ tập dữ liệu, nên phản ánh *mức độ tương đồng hậu kiểm*; **ARI và Jaccard trên tập bị che nhãn** là hai tiêu chí ưu tiên vì bất biến với hoán vị tên cụm.
- **Về so sánh công bằng trên Iris & Wine (Bảng 6 báo cáo):** Trên giao diện chạy đơn, `supervision_mask('fcm')` đánh dấu 0 điểm giám sát vì FCM không nhận chỉ dẫn; còn trong Bảng 6 của báo cáo, cả 5 thuật toán (kể cả FCM) đều được đánh giá trên **cùng tập điểm bị che** qua **30 seed** ở cả hai kịch bản (khởi tạo ngẫu nhiên và khởi tạo căn chỉnh theo trung bình điểm đã tiết lộ).
- **Khi thấy `ARI toàn bộ` giảm ở chế độ khởi tạo ngẫu nhiên:** Đó là hiện tượng **Label Switching** (tâm cụm 1, 2, 3 rơi lệch thứ tự so với chỉ số cụm trong bảng giám sát). Cách khắc phục ngay trên app: chọn **`Khởi tạo → Tự nhập bảng tâm`** để đặt đúng tâm khởi tạo tương ứng từng cụm.
