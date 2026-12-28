# Kịch bản bảo vệ đồ án phân cụm mờ bán giám sát

Mốc tập đề xuất: **7 phút báo cáo + 4 phút demo**. Các đoạn trích là lời nói. Dòng in đậm là thao tác hoặc nội dung cần chỉ trên màn hình.

## Phần 1 · Trình bày báo cáo

### 0:00–0:50 · Mở đầu

**Mở bìa, rồi chỉ hình bộ 20 điểm.**

> Em xin trình bày đồ án phân cụm mờ bán giám sát. Câu hỏi của đồ án là: nếu biết trước nhóm của một vài điểm, thông tin đó sẽ thay đổi kết quả phân cụm như thế nào?
>
> Với phân cụm mờ, mỗi điểm có một mức độ thuộc vào từng cụm. Ví dụ, một điểm có độ thuộc 0,7 vào cụm 1 và 0,3 vào cụm 2. Khi cần gán nhãn để đánh giá, em chọn cụm có độ thuộc lớn nhất. Đồ án tái hiện năm phương pháp, minh họa trên bộ 20 điểm và khảo sát thêm trên Iris và Wine.

### 0:50–2:00 · FCM và vòng lặp

**Chỉ công thức độ thuộc và công thức tâm mới trong mục 2.**

> FCM là phương pháp đối chứng không giám sát. App chọn tâm ban đầu rồi dùng khoảng cách để tính độ thuộc U. Với m bằng 2, nếu khoảng cách đến hai tâm là 1 và 2, em lấy nghịch đảo bình phương khoảng cách rồi chuẩn hóa, ra 0,8 và 0,2.
>
> Sau đó mỗi tâm được cập nhật bằng trung bình có trọng số, trong FCM trọng số là u mũ m. Tâm thay đổi thì khoảng cách thay đổi, nên em tính lại U và tiếp tục lặp. Demo dừng khi tâm dịch chuyển nhiều nhất không quá 10 mũ âm 7, hoặc đạt 500 vòng.

### 2:00–3:30 · Bài năm 2009 và cận dưới B

> Ba biến thể trong bài năm 2009 dùng B làm cận dưới cho độ thuộc. Nếu đặt B bằng 0,6 cho cụm 1 thì cụm 1 giữ ít nhất 0,6, và còn 0,4 để phân bổ.
>
> sSFCM với m lớn hơn 1 chia phần dư theo tỷ lệ FCM. Với m bằng 1, chi phí theo phần dư là tuyến tính, nên cụm gần nhất nhận hết phần dư. Cả hai cách đều dùng phần vượt cận dưới U trừ B để tính trọng số kéo tâm.
>
> eSFCM thêm entropy để phần dư thay đổi từ từ theo khoảng cách. Khi hai tâm cách điểm gần bằng nhau, phần dư được chia gần đều. Lambda điều chỉnh mức độ tập trung, còn bước cập nhật tâm dùng toàn bộ U.

### 3:30–4:30 · Bài năm 2021 và số mũ M′

> sSMC-FCM thay đổi số mũ tại đúng cặp điểm và cụm được chỉ dẫn. Nếu điểm 9 hướng về cụm 1, ô U của điểm 9 vào cụm 1 dùng M phẩy. Các ô khác vẫn dùng M. Độ thuộc cuối còn tùy khoảng cách, nên cụm đích vẫn có thể thua.
>
> Hàng chưa được chỉ dẫn dùng công thức FCM. Với hàng được chỉ dẫn, app rút bài toán còn một ẩn là độ thuộc vào cụm đích, rồi tìm nghiệm bằng Brent. Tâm mới vẫn là trung bình có trọng số, dùng số mũ tương ứng của mỗi ô.

### 4:30–5:35 · Chỉ số đánh giá

> Nhóm nội tại chấm hình học. Silhouette đo mức độ một điểm gần cụm của mình. CH so độ phân tán giữa cụm và trong cụm. DB thấp khi cụm gọn so với khoảng cách giữa các tâm. Dunn đo khe nhỏ nhất so với cụm rộng nhất. PBM kết hợp độ gọn và độ tách của tâm.
>
> Nhóm ngoại tại cần nhãn tham chiếu. Jaccard đếm tỷ lệ cặp được cả hai cách chia gom chung trong số các cặp được ít nhất một cách chia gom chung. ARI xét mức độ khớp sau khi hiệu chỉnh mức khớp kỳ vọng ngẫu nhiên. Để so lợi ích của chỉ dẫn, em chấm các thuật toán trên cùng tập điểm bị che nhãn.

### 5:35–7:00 · Kết quả và kết luận

**Chỉ bảng 20 điểm rồi chuyển sang Bảng 6.**

> Trong bộ 20 điểm, theo nhãn tham chiếu của đồ án, ID 9 và 10 thuộc nhóm 1. FCM xếp cả hai vào cụm 2. Khi thêm chỉ dẫn đủ mạnh, ARI toàn bộ tăng từ khoảng 0,62 lên 1, còn Silhouette giảm từ khoảng 0,46 xuống 0,41. Kết quả khớp nhãn hơn, nhưng mức tách cụm theo Silhouette giảm.
>
> Vì hai điểm đó được chỉ dẫn trực tiếp, em dùng Bảng 6 để bàn về các điểm chưa được chỉ dẫn. Bảng này so sánh cùng tập bị che qua 30 seed. Trên Iris với tâm căn chỉnh, eSFCM đạt ARI tập bị che trung bình khoảng 0,740 so với 0,729 của FCM. Trên Wine đã chuẩn hóa, FCM dẫn về ARI tập bị che trong cả hai kịch bản đã thử. Như vậy kết quả phụ thuộc vào dữ liệu, tâm khởi tạo và cách đưa chỉ dẫn. Sau đây em minh họa bằng dashboard.

## Phần 2 · Demo dashboard

**Chuẩn bị:** Chạy `python -m streamlit run app.py` từ thư mục repo và mở `http://127.0.0.1:8501`. Mở sẵn báo cáo ở bảng 20 điểm và Bảng 6 để có hình dự phòng.

### 0:00–1:15 · Tâm và độ thuộc qua các vòng

**Hướng dẫn → Chạy demo 20 điểm → Kết quả. Kéo Vòng lặp từ 0 sang 1 rồi tới vòng cuối.**

> Hai dấu tâm ở vòng 0 là tọa độ bắt đầu do đồ án chọn. Ở vòng 1, app đã dùng độ thuộc vòng 0 để cập nhật tâm rồi tính lại U. Cuối cùng, U1 của ID 9 và 10 khoảng 0,694, nên cả hai được gán vào cụm 1.

### 1:15–2:35 · Chỉ dẫn và bảng so sánh

**Chọn So sánh cả năm, giữ tọa độ gốc và Tâm demo cố định. Đặt B = 0,6, M′ = 8. Mở Giám sát → Chỉnh chỉ dẫn, chỉ ID 9–10, rồi bấm Chạy thuật toán và mở So sánh.**

> Hai dòng này hướng ID 9 và 10 về cụm 1. Trong nhóm dùng B, 0,6 là mức tối thiểu. Với sSMC-FCM, cụm đích xác định ô dùng M phẩy.
>
> Với điểm 9, FCM cho U1 khoảng 0,189, sSFCM khoảng 0,694 và sSMC-FCM khoảng 0,605. ARI toàn bộ tăng từ 0,6208 lên 1, còn Silhouette giảm từ 0,4605 xuống 0,4135. Chuyện này xảy ra vì một chỉ số đo độ khớp nhãn, chỉ số kia đo hình học.

**Nếu được hỏi điểm nào sai:** Chọn kết quả FCM, tới vòng cuối và bật **Mở nhãn thật để đối chiếu (hậu kiểm)**. Chỉ ID 9 và 10.

### 2:35–4:00 · Che nhãn và chỉnh chỉ dẫn trên Wine

**Chọn Wine, chuẩn hóa Z-score. Mở Giám sát → Tạo từ nhãn thật. Đặt 15%, Ngẫu nhiên, B = 0,60. Nếu thông số đã đúng mà chưa tạo chỉ dẫn, bấm Áp dụng che nhãn. Mở Chỉnh chỉ dẫn.**

> Lúc mới mở Wine, bảng hiện 0 điểm có chỉ dẫn. Khi chọn 15% ngẫu nhiên, app lấy 27 trên 178 điểm. App dùng nhãn gốc của 27 điểm để đưa chỉ dẫn, rồi giữ nhãn của 151 điểm còn lại để chấm. Cả 178 điểm vẫn tham gia phân cụm bằng các đặc trưng.
>
> Khi em đổi thiết lập tự động, bảng chỉnh chỉ dẫn cập nhật ngay. Chọn thêm ID chỉ hiện dòng để nhập. Điền B hoặc cụm đích mới thêm chỉ dẫn. Nếu đổi cấu hình tự động lần nữa, app thay bộ chỉ dẫn đang có.

**Nếu còn thời gian:** Chạy Wine và chỉ độ chính xác toàn bộ và độ chính xác trên điểm bị che. Dùng Bảng 6 để so FCM với các phương pháp khác trên cùng tập bị che. Ô “chưa giám sát” của FCM trên giao diện có thể tính trên cả bộ vì FCM không nhận chỉ dẫn.

## Câu hỏi dự phòng

- **Vì sao “tâm cố định” vẫn di chuyển?** Cố định là tọa độ khởi tạo. Thuật toán cập nhật tâm từ vòng 1.
- **Vì sao B bằng 0,6 đảm bảo nhãn đích trong demo?** Cụm đích giữ ít nhất 0,6, còn tổng của các cụm kia tối đa 0,4. M′ trong sSMC-FCM thay đổi hàm mục tiêu và cụm đích vẫn có thể thua.
- **Nếu dữ liệu không có nhãn gốc?** Có thể nhập chỉ dẫn tay và đánh giá hình học. ARI và Jaccard cần nhãn tham chiếu.
- **Có tái hiện hoàn toàn eSFCM không?** Với lambda bằng 1 trên tọa độ gốc, kết quả tính theo công thức công bố khác giá trị trong bảng của bài năm 2009. Báo cáo ghi phần đối chiếu và nguyên nhân chưa xác định.
- **Thầy mở code thì chỉ đâu?** `fit()` là vòng lặp, `update_membership()` tính U, `_center_weights()` tính trọng số kéo tâm và `_ssmc_row()` giải độ thuộc cho một điểm có cụm đích.
- **Nếu demo lỗi:** Mở bảng 20 điểm và ảnh giao diện trong PDF. Giải thích theo thứ tự chọn dữ liệu → nhập chỉ dẫn → chạy → xem vòng lặp → so sánh.

[Báo cáo PDF](reports/Bao_cao_Phan_cum_mo_ban_giam_sat.pdf) · [Slide](reports/Slides_Phan_cum_mo_ban_giam_sat.pptx) · [Hướng dẫn dashboard](docs/HUONG_DAN_SU_DUNG_VA_DEMO.md)
