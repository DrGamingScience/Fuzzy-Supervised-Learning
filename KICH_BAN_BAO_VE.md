# Phân cụm mờ bán giám sát

**Kịch bản bảo vệ · 13 phút cho cả báo cáo, mã nguồn và dashboard.** Các dòng mở đầu bằng chữ đậm là chỉ dẫn, phần trích dẫn là lời nói. Chừa 2 phút cho câu hỏi hoặc thao tác chậm.

**Trước giờ báo cáo** Mở PDF ở hình 20 điểm, đánh dấu Thủ tục 1 và Bảng 6. Trong VS Code mở src/algorithms.py tại _ssmc_row(), ghim tests/test_numerics.py. Chạy python -m streamlit run app.py trong môi trường .venv và mở tab Hướng dẫn. Dùng Alt + Tab để chuyển cửa sổ.

## 0:00–0:40 · Hai điểm ở ranh giới

**Báo cáo · Chỉ ID 9 và 10 trên hình bộ 20 điểm.**

> Kính thưa thầy, em xin bắt đầu từ hai điểm này. Nếu chỉ dựa vào khoảng cách, FCM xếp cả hai vào cụm 2. Theo nhãn tham chiếu của đồ án, cả hai thuộc nhóm 1. Nếu mình biết trước thông tin đó, mình có thể đưa nó vào quá trình phân cụm bằng cách nào? Và những điểm còn lại có được phân cụm tốt hơn không?

## 0:40–1:35 · Đọc một hàng của U

**Chỉ công thức cập nhật độ thuộc U, rồi đến tâm V.**

> Em dùng FCM làm mốc so sánh. Trong ma trận U, mỗi hàng ứng với một điểm, mỗi cột ứng với một cụm. Chẳng hạn, một hàng có hai giá trị 0,2 và 0,8 cho biết điểm này nghiêng về cụm 2. Tổng mỗi hàng bằng 1.
>
> Từ các tâm ban đầu, em tính độ thuộc theo khoảng cách. Sau đó em lấy trung bình có trọng số để cập nhật từng tâm. Với m bằng 2, trọng số là bình phương độ thuộc. Em lặp lại hai bước đến khi độ dịch chuyển lớn nhất của các tâm đủ nhỏ hoặc đạt giới hạn số vòng. Lát nữa trên dashboard em sẽ dừng ở vòng 0 và vòng 1 để minh họa đúng hai bước này.

## 1:35–2:35 · Ba cách phân bổ phần còn lại

**Báo cáo · Chỉ B trong nhóm phương pháp năm 2009.**

> Giả sử em yêu cầu độ thuộc của điểm 9 vào cụm 1 ít nhất bằng 0,6. Khi đó còn 0,4 để phân bổ. Với sSFCM khi m lớn hơn 1, phần còn lại chia theo tỷ lệ như FCM. Khi m bằng 1, nếu có một tâm gần nhất thì tâm đó nhận toàn bộ phần còn lại.
>
> Với eSFCM, thành phần entropy làm thay đổi cách chia phần này. Lambda điều chỉnh độ tập trung. Còn khi tính tâm, eSFCM dùng toàn bộ độ thuộc U, trong khi hai biến thể sSFCM dùng phần vượt cận dưới. Vậy nếu em chỉ biết cụm đích mà chưa muốn ấn định mức tối thiểu thì sao?

---

# Từ phương trình đến mã nguồn

## 2:35–3:30 · Vì sao cần tìm nghiệm?

**Báo cáo · Mở Thủ tục 1. Chỉ ô của điểm 9 tại cụm 1.**

> Với sSMC-FCM trong bài năm 2021, em thay số mũ M ở ô được chỉ dẫn bằng M phẩy. Chẳng hạn, ô này dùng số mũ 8, các ô khác dùng 2. Cụm đích vẫn có thể thua vì độ thuộc còn phụ thuộc khoảng cách.
>
> Khi cố định các tâm, em gọi độ thuộc vào cụm đích là q. Những cụm khác dùng cùng số mũ nên chia phần 1 trừ q theo tỷ lệ của FCM. Như vậy dù có nhiều cụm, em chỉ còn phải tìm một ẩn q. Em xin mở đoạn code thực hiện bước này.

## 3:30–5:00 · Lướt code trong 90 giây

**3:30 · VS Code. Mở cây src rồi chuyển thẳng đến _ssmc_row() trong algorithms.py.**

> Phần tính toán nằm trong algorithms.py. Em tách phần chạy thí nghiệm và phần tính chỉ số ra experiments.py và metrics.py. Dashboard gọi lại cùng phần tính toán mà em dùng trong kiểm thử.

**3:50 · Chỉ lần lượt zero, logsumexp, brentq và expit.**

> Trước tiên, nếu điểm trùng tâm thì em chia đều độ thuộc giữa các tâm trùng điểm. Với khoảng cách dương, em đổi biến sang logit của q và dùng logsumexp để tính tổng trọng số trong miền log. Cách này giúp xử lý những khoảng cách chênh lệch lớn.
>
> Ở dòng brentq, em truyền vào hàm cần tìm nghiệm và hai đầu khoảng trái dấu. Hàm tăng đơn điệu nên có một nghiệm duy nhất. Sau khi kiểm tra phần dư, em dùng expit để đổi nghiệm về q và chia phần còn lại cho các cụm khác.

**4:40 · Mở tests/test_numerics.py, chỉ một kiểm thử.**

> Em kiểm tra tổng mỗi hàng U, điều kiện tối ưu và các trường hợp biên. Em cũng đối chiếu với bảng bài báo trong test_paper.py. Bây giờ em xin quay lại báo cáo để giải thích cách đánh giá kết quả.

## 5:00–5:50 · Hai câu hỏi khi đọc kết quả

**Báo cáo · Chỉ cột Silhouette và ARI của bộ 20 điểm.**

> Em dùng Silhouette để xem các cụm có gọn và tách nhau tốt không. Với ARI và Jaccard theo cặp, em xem cách chia nhóm có khớp nhãn tham chiếu không. Các chỉ số này được tính sau khi chọn cụm có độ thuộc cao nhất cho từng điểm. Em sẽ thử xem hai cách đánh giá có cùng tăng khi em thêm chỉ dẫn hay không.

---

# Kiểm chứng trên 20 điểm

## 5:50–7:00 · Cho thầy xem một vòng lặp

**Dashboard · Hướng dẫn → Chạy demo 20 điểm → Kết quả. Kiểm tra sSFCM (m > 1), B = 0,6 và Tâm demo cố định. Kéo Vòng lặp về 0.**

> Đây là hai tâm ban đầu do đồ án chọn để có thể lặp lại thí nghiệm. Ở vòng 0 đã có độ thuộc tương ứng với hai tâm này. Em sẽ chuyển sang vòng 1, thầy có thể quan sát cả vị trí tâm và hàng của điểm 9.

**Kéo sang vòng 1, dừng vài giây rồi chuyển đến vòng cuối.**

> Ứng dụng dùng U của vòng trước để cập nhật tâm rồi tính lại U theo tâm mới. Đến vòng cuối, độ thuộc vào cụm 1 của cả điểm 9 và 10 xấp xỉ 0,694. Với hai cụm, giá trị này lớn hơn 0,5 nên cả hai được xếp vào cụm 1.

## 7:00–8:05 · Dự đoán trước khi bấm chạy

**Giám sát → Chỉnh chỉ dẫn → Bảng danh sách gọn. Nhấp đúp ô B của ID 9, gõ 0.75 và nhấn Enter. Giữ ID 10 ở 0,6.**

> Em chỉ thay đổi một ô. Kết quả cũ là khoảng 0,694. Nếu công thức cận dưới được cài đặt đúng thì sau khi chạy lại, U1 của điểm 9 phải đạt ít nhất 0,75. Thầy có thể kiểm tra cùng em ngay trên bảng.

**Chạy thuật toán → Kết quả → vòng cuối. Đọc đúng số trên màn hình ở hàng 9, cột U1.**

> Đây là giá trị U1 em vừa tính được. Mức 0,75 là phần phải dành cho cụm 1. Cụm này vẫn có thể nhận thêm một phần trong 0,25 còn lại.

## 8:05–8:35 · Khôi phục điều kiện so sánh

**Giám sát → Chỉnh chỉ dẫn → Khôi phục preset. Xác nhận ID 9 và 10 đều hướng về cụm 1 với B = 0,6. Chọn So sánh cả năm, tọa độ gốc, Tâm demo cố định, m / M = 2, M′ = 8 và lambda = 1. Chạy thuật toán → So sánh.**

> Em đưa điểm 9 về cấu hình ban đầu để so sánh cả năm phương pháp trên cùng dữ liệu và cùng tâm xuất phát. Nhóm dùng B nhận cận dưới 0,6. Riêng sSMC-FCM dùng cụm đích và số mũ 8.

---

# Đọc kết quả và chuyển sang Wine

## 8:35–9:50 · ARI tăng, Silhouette giảm

**So sánh · Chỉ hai hàng FCM và sSFCM (m > 1). Đọc cột ARI tất cả và Silhouette.**

> Khi thêm chỉ dẫn, ARI toàn bộ tăng từ 0,6208 lên 1, trong khi Silhouette giảm từ 0,4605 xuống 0,4135. Nghĩa là phân hoạch mới khớp hoàn toàn với nhãn tham chiếu, nhưng theo Silhouette thì các cụm tách nhau kém hơn.
>
> Quay lại điểm 9, U1 ở FCM chỉ khoảng 0,189. Với sSFCM giá trị này lên khoảng 0,694, còn sSMC-FCM là khoảng 0,605. Hai cách đưa chỉ dẫn cho cùng quyết định gán cụm dù độ thuộc khác nhau.
>
> Tuy nhiên, chính hai điểm được sửa cũng là hai điểm em đã chỉ dẫn. ARI bằng 1 ở đây chưa trả lời được câu hỏi thứ hai. Em xin chuyển sang Wine để xem xét riêng những điểm chưa được tiết lộ nhãn.

**Nếu cần chỉ trực tiếp U1, mở Kết quả, chọn từng thuật toán và xem hàng 9 ở vòng cuối. Khi thiếu giờ, bỏ đoạn đọc ba giá trị U1.**

## 9:50–11:35 · Giữ lại nhãn của 151 điểm

**Chọn Wine, Z-score, C = 3, So sánh cả năm. Đặt m / M = 2, M′ = 8, lambda = 0.2, Lấy mẫu theo seed, seed = 0. Mở Dữ liệu.**

> Wine có 178 mẫu với 13 đặc trưng. Em chuẩn hóa vì các cột có thang đo khác nhau. Hình trên màn hình là phép chiếu PCA xuống hai chiều. Thuật toán vẫn tính khoảng cách trên đủ 13 chiều đã chuẩn hóa.

**Giám sát → Tạo từ nhãn thật. Chọn Phân tầng đều theo lớp, 15%, B = 0,6. Bấm Áp dụng che nhãn kể cả khi các ô đã đúng. Mở Chỉnh chỉ dẫn, chỉ số 27/178 rồi chạy.**

> Em tiết lộ 27 nhãn, lấy theo từng lớp. Cả 178 điểm vẫn tham gia phân cụm. Với 151 điểm còn lại, em giữ nhãn để chấm sau khi chạy. Như vậy em có thể kiểm tra chất lượng trên những điểm chưa được chỉ dẫn.

**So sánh · Chỉ một chỉ số hình học của lần chạy.**

> Đây là một lần chạy. Trên giao diện, FCM bỏ qua chỉ dẫn nên cột chưa giám sát của FCM tính trên cả 178 điểm. Để so sánh công bằng trên cùng 151 điểm, em xin trở lại Bảng 6 trong báo cáo.

---

# Trở lại câu hỏi ban đầu

## 11:35–12:35 · So sánh trên cùng tập bị che

**Báo cáo · Bảng 6. Chỉ hai phần A và B rồi đọc cột ARI chưa giám sát.**

> Em chạy 30 seed, từ 0 đến 29. Trong mỗi lần so sánh, năm thuật toán dùng chung tâm khởi tạo và được chấm trên cùng tập bị che. Ở phần A, em lấy mẫu tâm theo seed. Ở phần B, em lấy trung bình các điểm đã tiết lộ trong từng lớp làm tâm đầu.
>
> Trên Iris ở phần B, eSFCM đạt ARI trung bình 0,7397 so với 0,7285 của FCM. Khi ghép theo seed, eSFCM cao hơn FCM ở 18 trong 30 lần. Trên Wine đã chuẩn hóa, FCM có ARI trung bình cao nhất ở cả hai cách khởi tạo, cùng đạt 0,8953.

## 12:35–13:00 · Kết luận

**Giữ Bảng 6 trên màn hình, quay về phía thầy.**

> Trở lại hai câu hỏi ban đầu, em có thể đưa tri thức vào quá trình phân cụm bằng cận dưới hoặc bằng cách thay đổi số mũ. Còn trên các điểm chưa được chỉ dẫn, lợi ích thay đổi theo dữ liệu và cách khởi tạo. Vì vậy em đánh giá riêng các điểm này và đối chiếu thêm chất lượng hình học. Em xin cảm ơn thầy.

## Khi thầy hỏi hoặc còn thời gian

**Nếu cần kết thúc trong 10 phút** Giữ phần code và thử B = 0,75. Rút 45 giây ở phần phân bổ độ thuộc, 30 giây ở phần chỉ số, 45 giây ở thao tác xem vòng, 30 giây ở đoạn đọc U1 và 30 giây ở phần PCA. Vẫn chốt bằng Bảng 6.

**Nếu còn 1 phút · Đổi C** Quay lại Wine, giữ seed và cấu hình che nhãn, đổi C từ 3 lên 4. Kiểm tra vẫn có 27/178 điểm được chỉ dẫn, chạy lại và mở Jaccard của sSFCM trên tập chưa giám sát.

> Khi số cụm khác số lớp, em vẫn so sánh từng cặp. Nếu nhãn gốc ghép AB và CD, còn dự đoán tách A, B và giữ CD thì chỉ một trong hai cặp khớp. Jaccard bằng 0,5.

**Nếu thầy hỏi khả năng dùng dữ liệu riêng** Chỉ mục nhập bảng, tải CSV hoặc Excel và nút tải ZIP trong Kết quả. Nếu ứng dụng chậm, dùng hình giao diện và bảng kết quả trong báo cáo. Dừng trước phút 15.