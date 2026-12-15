# Bộ Câu Hỏi Kiểm Tra Kiến Thức & Phản Biện Bảo Vệ Đồ Án
**Đề tài:** Phân cụm Mờ Bán giám sát (FCM, sSFCM, eSFCM, sSMC-FCM & Metrics đánh giá)  
**Tài liệu gốc:** Endo et al. (2009), Khang et al. (2021), Vendramin et al. (2010)

---

## PHẦN A: 10 CÂU HỎI KIỂM TRA KIẾN THỨC NỀN TẢNG (Tự kiểm tra nhanh)

### 1. Ràng buộc cơ bản của ma trận độ thuộc mờ $U$ là gì?
- Mỗi phần tử $u_{ik} \in [0, 1]$ và tổng mỗi hàng $\sum_{k=1}^{C} u_{ik} = 1$ (ràng buộc simplex).
- Với $C$ cụm, nhãn cứng suy ra từ $U$ bằng $\arg\max_k u_{ik}$ (trong đồ án, quy ước hòa chọn cụm có ID nhỏ nhất).

### 2. Thuật toán tối ưu xen kẽ (Alternating Optimization) trong đồ án hoạt động theo thứ tự nào?
- Vòng 0: từ tâm khởi tạo $V^{(0)}$, tính ma trận độ thuộc $U^{(0)}$.
- Mỗi vòng $t \ge 1$: (1) cập nhật tâm mới $V^{(t)}$ từ $U^{(t-1)}$, (2) tính lại $U^{(t)}$ từ chính $V^{(t)}$ để mọi snapshot $(U^{(t)}, V^{(t)})$ đồng nhất trạng thái.
- Dừng khi dịch chuyển tâm lớn nhất $\max_k \|V_k^{(t)} - V_k^{(t-1)}\|_2 \le \varepsilon$ (mặc định $10^{-7}$) hoặc đạt `max_iter`.

### 3. Vai trò của tham số mờ hóa $m > 1$ trong FCM là gì?
- Khi $m \to 1^+$: phân cụm tiến về phân cụm cứng (K-means), độ thuộc tập trung vào $0$ hoặc $1$.
- Khi $m \to \infty$: độ thuộc tiến về phân bố đều $1/C$ (mờ tối đa). Giá trị phổ biến là $m = 2$.

### 4. Ma trận giám sát $B = (b_{ik})$ trong Endo et al. (2009) có ý nghĩa gì? Có bắt buộc $u_{ik} = b_{ik}$ không?
- $b_{ik} \in [0, 1]$ với $\sum_k b_{ik} \le 1$ là **cận dưới độ thuộc** ($u_{ik} \ge b_{ik}$), **không** ép $u_{ik} = b_{ik}$.
- Phần dư $(1 - \sum_j b_{ij})$ vẫn được phân phối cho các cụm theo công thức của từng biến thể (`sSFCM m>1`, `sSFCM m=1`, `eSFCM`).
- Chỉ khi $\sum_j b_{ij} = 1$ thì phần dư bằng 0 và hàng $U_i$ mới cố định bằng $B_i$.

### 5. Trọng số cập nhật tâm của 5 thuật toán khác nhau như thế nào?
| Thuật toán | Trọng số cập nhật tâm $V_k$ | Nguồn |
|---|---|---|
| `FCM` | $u_{ik}^m$ | Khang 2021 (3) |
| `sSFCM (m > 1)` | $|u_{ik} - b_{ik}|^m$ | Endo 2009 (4) |
| `sSFCM (m = 1)` | $|u_{ik} - b_{ik}|$ | Endo 2009 (4) |
| `eSFCM` | $u_{ik}$ | Endo 2009 (10) |
| `sSMC-FCM` | $u_{ik}^{m_{ik}}$ (với $m_{ik} = M'$ tại cụm đích, $M$ ở ô khác) | Khang 2021 (10) |

### 6. Tại sao trong `sSMC-FCM`, tăng $M' > M$ lại kéo điểm về cụm đích?
- Vì $u_{ik} \in (0, 1)$, khi số mũ $M'$ lớn hơn $M$ thì $u_{ik}^{M'}$ nhỏ hơn nhiều so với $u_{ik}^M$.
- Để tối thiểu hóa hàm mục tiêu $J = \sum u_{ik}^{m_{ik}} d_{ik}^2$, thuật toán được "thưởng" (giảm đóng góp chi phí vào $J$) khi tăng độ thuộc $u_{ik^*}$ tại cột có số mũ lớn $M'$.

### 7. Tại sao cần tách riêng nhãn tham chiếu `reference` khỏi dữ liệu `X`?
- Để tránh **rò rỉ dữ liệu (data leakage)**: thuật toán phân cụm chỉ được nhìn thấy tọa độ $X$ và phần chỉ dẫn giám sát đã tiết lộ ($B$ hoặc `targets` trên tập con nhỏ, ví dụ ID 9–10). Nhãn tham chiếu chỉ dùng **sau khi fit xong** để tính ARI và Jaccard.

### 8. Sự khác biệt giữa Metrics nội tại (hình học) và Metrics ngoại tại là gì?
- **Nội tại (Silhouette, CH, DB, Dunn, PBM):** Không cần nhãn thật; đo độ gọn trong cụm và độ tách biệt giữa các cụm theo khoảng cách Euclid.
- **Ngoại tại (ARI, Jaccard theo cặp):** So sánh phân hoạch dự đoán với nhãn tham chiếu bằng cách đếm cặp điểm $(a, b, c, d)$, **bất biến khi đổi tên cụm** (cụm 1 ↔ cụm 2 cho kết quả y hệt).

### 9. Quy ước chiều tốt (↑ / ↓) của 7 metrics trong đồ án là gì?
- **Lớn hơn tốt hơn (↑):** Silhouette, Calinski–Harabasz (CH), Dunn gốc, PBM, ARI, Jaccard theo cặp.
- **Nhỏ hơn tốt hơn (↓):** Davies–Bouldin (DB).

### 10. Làm thế nào hệ thống đảm bảo ổn định số học khi $m, M'$ lớn hoặc $d_{ik}^2 = 0$?
- Khi $d_{ik}^2 = 0$ (điểm trùng tâm): chia đều độ thuộc cho các tâm trùng (FCM/sSMC), không chia cho 0.
- Khi tính $U$ của FCM và trọng số tâm: chuyển sang **miền log** và trừ `min`/`max` theo hàng/cột trước khi lấy `exp` để tránh underflow/overflow.
- Khi khoảng cách bị overflow hoặc underflow về 0 dù điểm khác tâm: báo lỗi rõ ràng yêu cầu đổi thang đo thay vì trả `NaN`/`Inf`.

---

## PHẦN B: 12 CÂU HỎI KHÓ / PHẢN BIỆN HỘI ĐỒNG HAY HỎI NHẤT

### Câu 1 (Bẫy số 1): *"Tại sao khi tăng giám sát (B = 0.6 hoặc M' = 8), ARI đạt tuyệt đối 1.0 mà 4/5 chỉ số hình học (Silhouette, CH, DB, PBM) lại XẤU HƠN cả FCM không giám sát?"*
- **Trả lời chuẩn:**
  - Đây là **nghịch lý hình học vs ngữ nghĩa** có chủ ý của bộ 20 điểm chuẩn (1 thanh ngang + 1 thanh dọc, hình học dị hướng).
  - Xét thuần khoảng cách Euclid, hai điểm biên ID 9 `(7.0, 4.5)` và ID 10 `(7.0, 5.5)` nằm gần tâm thanh dọc (Cụm 2) hơn tâm thanh ngang (Cụm 1), nên FCM gán nhầm chúng sang Cụm 2 (`ARI = 0.6208`) nhưng lại tạo ra 2 cụm gọn hơn về mặt hình học (`Silhouette = 0.4605`).
  - Khi thông tin bán giám sát kéo ID 9–10 về đúng Cụm 1 theo ngữ nghĩa (`ARI = 1.0`), cụm 1 dài ra nên độ phân tán nội cụm tăng lên → Silhouette (`0.4135`), CH (`16.94`), PBM (`18.90`) giảm và DB (`0.8953`) tăng; chỉ có Dunn tăng (`0.1741 → 0.2051`) do khoảng cách cực tiểu giữa 2 cụm tăng lên.
  - **Thông điệp chốt:** Chỉ số nội tại giả định cụm dạng cầu/lồi nên **không đủ** để đánh giá bài toán bán giám sát; đó chính là lý do phải kết hợp cả chỉ số nội tại và ngoại tại.

### Câu 2 (Bẫy số 2): *"Ở mức B = 0.3 hoặc M' = 4, tại sao `ARI tất cả` vẫn là 0.6208 nhưng `ARI chưa giám sát` lại nhảy vọt lên 1.0? Có phải giám sát yếu đã làm tốt hơn cho 18 điểm còn lại không?"*
- **Trả lời chuẩn:**
  - **Không phải!** Đây là hiện tượng do cấu trúc bộ 20 điểm: ngay từ FCM thuần, **18 điểm còn lại đã được phân cụm đúng 100%**, chỉ duy nhất 2 điểm biên ID 9 và 10 bị gán nhầm.
  - Khi đặt chỉ dẫn cho ID 9–10 ở mức yếu (`B = 0.3` / `M' = 4`), $U_{9,1}$ tăng từ `0.1887` lên `0.4517` (sSFCM) hoặc `0.4287` (sSMC) — vẫn nhỏ hơn `0.5` nên nhãn cứng của ID 9–10 chưa đổi → `ARI tất cả` vẫn giữ nguyên `0.6208`.
  - Tuy nhiên, `ARI chưa giám sát` loại bỏ các điểm đã tiết lộ chỉ dẫn (ID 9–10) ra khỏi tập đánh giá, nên trên 18 điểm còn lại đạt `1.0`. Nhờ hiểu rõ điều này, đồ án luôn hiển thị **song song cả hai phạm vi** (Toàn bộ & Chưa giám sát) để tránh ngộ nhận.

### Câu 3 (Bẫy số 3): *"Tại sao ở B = 0.3 / M' = 4, tất cả 7 metrics của 5 thuật toán lại giống hệt nhau, mặc dù độ thuộc $U_9$ của các thuật toán khác hẳn nhau (0.19 vs 0.30 vs 0.43 vs 0.45)?"*
- **Trả lời chuẩn:**
  - Vì cả 7 chỉ số hiện tại (theo khảo sát Vendramin et al. 2010) đều tính trên **nhãn cứng (`argmax U`)**, nên chúng bị **"điểm mù"** trước những cải thiện mềm của ma trận $U$ khi giá trị chưa vượt ngưỡng đảo nhãn `0.5`.
  - **Hướng cải thiện cụ thể:** Bổ sung nhóm **chỉ số hợp lệ mờ (Fuzzy Validity Indices)** như **Xie–Beni (XB)**, **Partition Coefficient (PC)**, **Partition Entropy (PE)** để đánh giá trực tiếp trên $U$ và tâm mờ $V$.

### Câu 4 (Sai khác bài báo): *"Tại sao `eSFCM` của bạn chạy với $\lambda = 1$ lại ra $U_{1,2} \approx 1.13 \times 10^{-21}$, khác hẳn con số `0.24` trong Table IV của Endo et al. (2009)? Có phải bạn cài sai công thức không?"*
- **Trả lời chuẩn:**
  - Em đã kiểm chứng theo 2 cách độc lập: (1) thay trực tiếp tâm công bố ở Table V `(4.60, 5), (8.33, 5)` và điểm $X_1=(0, 4.5)$ vào chính công thức (14) của bài 2009 vẫn cho $U_{1,2} \approx 1.13 \times 10^{-21}$; (2) tối ưu độc lập hàm mục tiêu (9) bằng `scipy.optimize.minimize(method='SLSQP')` khớp hoàn toàn với code `src` (sai số $\le 2 \times 10^{-7}$).
  - **Phát hiện thực nghiệm thêm:** Vì $\exp(-\lambda d^2)$ **không bất biến theo tỷ lệ thang đo**, trên tọa độ gốc có $d^2 \in [10, 80]$ thì $\lambda = 1$ làm softmax suy biến gần như phân hoạch cứng. Khi giảm $\lambda = 0.05$ (tương đương chuẩn hóa khoảng cách), `eSFCM` hội tụ về tâm `(4.77, 5)` và `(8.25, 5)` — rất gần Table V `(4.60, 5), (8.33, 5)`.
  - Đồ án giữ đúng công thức (14), không ép số khớp bảng và luôn hiển thị cảnh báo minh bạch trên UI/ZIP.

### Câu 5: *"Tại sao bảng so sánh 5 thuật toán lại không có cột hàm mục tiêu $J$ để xem thuật toán nào tối ưu hơn?"*
- **Trả lời chuẩn:**
  - Vì mỗi họ thuật toán định nghĩa hàm mục tiêu $J$ khác nhau: FCM dùng $\sum u_{ik}^m d_{ik}^2$, sSFCM dùng phần dư $\sum |u_{ik}-b_{ik}|^m d_{ik}^2$, eSFCM cộng thêm số hạng entropy $\lambda^{-1}\sum (u_{ik}-b_{ik})\log|u_{ik}-b_{ik}|$ (có thể âm), còn sSMC thay đổi số mũ $m_{ik}$.
  - So sánh chéo giá trị $J$ giữa các hàm khác định nghĩa là **vô nghĩa về mặt toán học**. Vì vậy $J$ chỉ được dùng để theo dõi **tính hội tụ đơn điệu giảm trong nội bộ từng thuật toán**.

### Câu 6: *"So sánh ưu nhược điểm giữa cách giám sát bằng $B$ (Endo 2009) và bằng $M'$ (Khang 2021). Thực tế nên chọn cách nào?"*
- **Trả lời chuẩn:**
  - **sSFCM (Endo 2009):** Có nghiệm đóng (nhanh hơn), cho phép biểu diễn mức tin cậy mềm chi tiết qua $b_{ik} \in [0, 1]$ cho từng điểm. **Nhược điểm:** Người dùng khó chọn đúng giá trị số học của $B$; nếu đặt $B=1$ thì trọng số phần dư $|U-B|^m = 0$, điểm đó mất tác dụng kéo tâm cụm.
  - **sSMC-FCM (Khang 2021):** Người dùng chỉ cần cung cấp **nhãn cụm đích** (tự nhiên hơn trong thực tế gán nhãn) và dùng một tham số chung $M'$. **Nhược điểm:** Không có nghiệm đóng nên phải giải phương trình phi tuyến mỗi vòng (chậm hơn), và bản đầy đủ cần bước chọn $M'$ tự động theo $\alpha$.

### Câu 7: *"Tại sao trong `sSMC-FCM` bạn đổi biến sang tọa độ logit $z = \log\frac{q}{1-q}$ và dùng `brentq` thay vì giải trực tiếp theo $q \in (0, 1)$?"*
- **Trả lời chuẩn:**
  - Nếu giải trực tiếp trên $q \in (0, 1)$, khi $q$ rất sát $0$ hoặc $1$ (như khi $M'$ lớn hoặc khoảng cách chênh lệch lớn), biểu thức $q^{M'-1}/(1-q)^{M-1}$ dễ bị tràn số/triệt tiêu và mất chính xác dấu phẩy động.
  - Đổi sang logit $z \in (-\infty, +\infty)$ biến phương trình thành:
    $$-(M'-1)\operatorname{logaddexp}(0, -z) + (M-1)\operatorname{logaddexp}(0, z) + \text{const} = 0$$
  - Hàm này **trơn, đơn điệu chặt trên toàn $\mathbb{R}$**, dễ chặn khoảng `[-bound, bound]` đảm bảo đổi dấu, và `brentq` đảm bảo hội tụ chắc chắn với sai số `1e-12` (khác với Newton có thể phân kỳ nếu chọn điểm đầu xấu).

### Câu 8: *"Khi chạy thử với seed ngẫu nhiên (30 seeds), tại sao các thuật toán bán giám sát đôi khi lại rơi về ARI = 0.6208 hoặc 0.3304?"*
- **Trả lời chuẩn:**
  - Có hai nguyên nhân:
    1. **Hoán vị chỉ số cụm (Label Switching):** Khi lấy mẫu tâm ngẫu nhiên, cụm mang chỉ số 1 có thể rơi vào nhóm bên phải (ID 11–20), lúc đó chỉ dẫn `ID 9, 10 → cụm 1` vô tình kéo ID 9–10 về phía nhóm phải.
    2. **Cực trị địa phương:** Đặc biệt rõ ở `sSFCM (m=1)` (min ARI = `0.3304`) vì cập nhật cứng dạng K-means dễ mắc kẹt ở cực trị địa phương sau 2–5 vòng.
  - **Giải pháp cải thiện:** Dùng **khởi tạo có nhận thức giám sát** (khởi tạo tâm cụm $k$ bằng trung bình các điểm có chỉ dẫn vào cụm $k$ trước khi lấy mẫu ngẫu nhiên các cụm còn lại).

### Câu 9: *"Tại sao phải viết nhánh riêng cho `sSFCM (m=1)` mà không dùng công thức `sSFCM (m>1)` với `m = 1.00001`?"*
- **Trả lời chuẩn:**
  - Trong công thức $u_{ik}^{\text{FCM}} \propto (d_{ik}^2)^{-1/(m-1)}$, khi $m = 1$ sẽ chia cho $0$. Nếu xấp xỉ $m = 1.00001$, số mũ $-10^5$ gây tràn số hoặc sai số làm tròn khi có hai cụm gần bằng nhau.
  - Về bản chất toán học (Endo 2009, công thức (8)), tại $m=1$ hàm mục tiêu tuyến tính theo $u_{ik}$ nên nghiệm tối ưu là nghiệm góc đơn hình: gán toàn bộ phần dư cho cụm có $d_{ik}^2$ nhỏ nhất (hòa chọn ID nhỏ hơn). Tách nhánh riêng vừa chính xác tuyệt đối vừa khớp 20/20 hàng Table III (2009).

### Câu 10: *"Độ phức tạp tính toán của hệ thống thế nào nếu chạy trên dữ liệu lớn hơn (ví dụ $N = 10{,}000$)?"*
- **Trả lời chuẩn:**
  - Benchmark thực tế ở $N=500, D=5, C=4$ (10% giám sát): `FCM` / `sSFCM` mất **3.5 ms**, `sSFCM1` / `eSFCM` mất **0.9–1.5 ms**, còn `sSMC-FCM` mất **55.3 ms** do vòng lặp Python gọi `brentq` cho từng điểm có giám sát.
  - Về metrics: `CH`, `DB`, `PBM` có độ phức tạp $O(N \cdot C)$, còn `Silhouette` và `Dunn` dùng ma trận khoảng cách cặp `cdist(X, X)` có độ phức tạp **$O(N^2)$** về thời gian và bộ nhớ.
  - Khi mở rộng lên $N \ge 10^4$, cần: (1) vector hóa Newton–Raphson có fallback `brentq` cho `sSMC`, (2) thêm cờ `save_history=False` để không lưu toàn bộ snapshot, và (3) dùng `sklearn` hoặc lấy mẫu cho Silhouette/Dunn.

### Câu 11: *"Làm sao em chứng minh code thực sự tính đúng công thức chứ không phải hardcode hay chỉnh tham số cho khớp bảng?"*
- **Trả lời chuẩn:**
  - Bộ 139 tests trong `tests/` kiểm chứng đa tầng độc lập:
    1. `test_paper.py` dùng bộ tối ưu tổng quát **`scipy.optimize.minimize(..., method='SLSQP')`** trực tiếp trên 5 hàm mục tiêu $J$ tại tâm cố định (không gọi hàm cập nhật `U` của `src`) — kết quả khớp với `src` sai số $\le 2 \times 10^{-7}$.
    2. `test_algorithms.py` kiểm tra trực tiếp điều kiện **KKT** ($m_{ik} u_{ik}^{m_{ik}-1} d_{ik}^2$ bằng nhau trong từng hàng) trên dữ liệu tổng quát nhiều cụm ($C > 2$).
    3. Chính việc phát hiện và công bố minh bạch 2 sai khác từ bài báo gốc (`eSFCM` Table IV–V 2009 và `sSMC M'=4` ID 17/19 in `0.11` thay vì `0.10452`) chứng minh code bám sát công thức toán học chứ không ép khớp bảng.

### Câu 12: *"Tại sao chỉ làm trên bộ 20 điểm? Đồ án có ý nghĩa gì và hướng phát triển tiếp theo là gì?"*
- **Trả lời chuẩn:**
  - Bộ 20 điểm tuy nhỏ nhưng là **bài toán chuẩn (canonical benchmark)** dùng chung trong cả hai bài báo Endo (2009) và Khang (2021), được thiết kế đặc biệt (hình chữ T dị hướng) để bộc lộ rõ điểm yếu của FCM và cơ chế kéo điểm biên của từng thuật toán.
  - Lõi `src/` thực tế đã viết tổng quát cho mọi ma trận $X \in \mathbb{R}^{N \times D}$ và $C \ge 2$ cụm (đã kiểm chứng trên dữ liệu tổng hợp $N=500, D=5, C=4$).
  - Hướng phát triển (`LATER-001..004` + mở rộng): nạp CSV dữ liệu thực (Iris, Wine, dữ liệu mất cân bằng), bổ sung Fuzzy Validity Indices (Xie–Beni, PC, PE), khởi tạo nhận thức giám sát, và cài đặt chọn $M'$ tự động theo $\alpha$.

---

## PHẦN C: KỊCH BẢN DEMO TRỰC TIẾP 5 PHÚT (KHÔNG LỖI)

1. **Khởi động trước giờ bảo vệ:** `python -m streamlit run app.py` → mở sẵn `http://127.0.0.1:8501`.
2. **Bước 1 (30s):** Mở expander **Dữ liệu và nhóm tham chiếu** → chỉ rõ 20 điểm, đặc biệt vị trí biên của **ID 9 & 10**, nhấn mạnh nhãn tham chiếu không đưa vào `X`.
3. **Bước 2 (45s):** Chọn **FCM**, giữ **Tâm demo cố định** → bấm **Chạy thuật toán** → chỉ $U_{9,1} \approx 0.1887$ (gán nhầm Cụm 2, `ARI = 0.6208`).
4. **Bước 3 (60s):** Chuyển **sSFCM (m > 1)**, đổi Preset B từ `0.3` ($U_9 \approx 0.4517$, chưa đổi nhãn) lên `0.6` ($U_9 \approx 0.6938$, đảo về Cụm 1, `ARI = 1.0`). Kéo thanh trượt **Vòng lặp** từ `0 → cuối` để chứng minh xem snapshot trực tiếp không fit lại.
5. **Bước 4 (60s):** Chuyển **sSMC-FCM**, thử `M' = 4` ($0.4287$) và `M' = 8` ($0.6045$). Chỉ rõ cột `B` đã bị khóa vì `sSMC` dùng `M'` và cụm đích.
6. **Bước 5 (90s):** Chuyển chế độ **So sánh cả năm** (`B = 0.6`, `M' = 8`) → bấm chạy → chỉ bảng so sánh:
   - Nhấn mạnh **Nghịch lý Hình học vs ARI** (Silhouette giảm từ 0.46 → 0.41 khi ARI tăng 0.62 → 1.0).
   - Chỉ cảnh báo minh bạch của **eSFCM**.
   - Bấm **Tải ZIP** để chốt khả năng tái lập thực nghiệm.
