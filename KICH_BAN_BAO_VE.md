# Kịch bản bảo vệ đồ án phân cụm mờ bán giám sát

Mốc tập đề xuất: **8 phút báo cáo + 6–7 phút demo**. Các đoạn trích là lời nói. Dòng in đậm là thao tác hoặc nội dung cần chỉ trên màn hình.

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

### 3:30–5:10 · Bài năm 2021 và cách giải phương trình trong code

> sSMC-FCM thay đổi số mũ tại đúng cặp điểm và cụm được chỉ dẫn. Nếu điểm 9 hướng về cụm 1, ô U của điểm 9 vào cụm 1 dùng M phẩy. Các ô khác vẫn dùng M. Độ thuộc cuối còn tùy khoảng cách, nên cụm đích vẫn có thể thua.
>
**Mở Thủ tục 1 ở mục 2.2 hoặc `_ssmc_row()` trong `src/algorithms.py`. Chỉ ba đoạn: `logsumexp`, `brentq`, `expit`.**

> Ở nhóm phương pháp 2009, khi biết tâm và cận dưới B, em có quy tắc trực tiếp để chia phần dư. Còn trong sSMC-FCM 2021, riêng ô cụm đích có số mũ M phẩy khác M. Vì các độ thuộc phải cộng lại bằng 1, các lũy thừa với số mũ khác nhau bị ghép trong cùng một phương trình. Công thức chuẩn hóa độ thuộc của FCM không còn áp dụng cho cả hàng đó.

> Em giữ các tâm cố định và xử lý từng điểm. Nếu điểm chưa được chỉ dẫn, hoặc M phẩy bằng M, em dùng công thức FCM. Với điểm được chỉ dẫn, gọi q là độ thuộc vào cụm đích. Các cụm còn lại cùng số mũ M nên chia phần 1 trừ q theo tỷ lệ khoảng cách kiểu FCM. Vậy phần cần tìm bằng phương pháp số chỉ còn một ẩn q, dù có bao nhiêu cụm.

> Ví dụ với hai cụm, M bằng 2 và M phẩy bằng 8, phương trình là 8 nhân bình phương khoảng cách đến cụm đích nhân q mũ 7, bằng 2 nhân bình phương khoảng cách đến cụm kia nhân 1 trừ q. Với khoảng cách dương, vế trái tăng từ 0, vế phải giảm về 0, nên có đúng một điểm cân bằng. Code tìm điểm cân bằng này.

**Giải thích Brent trong 30–45 giây.** Chỉ lần lượt `logsumexp` → `brentq` → `expit`.

> Trong code, em đổi từ q sang z bằng log của q chia 1 trừ q. Cách này cho phép tính trong miền log để ổn định hơn khi số mũ lớn hoặc khoảng cách chênh lệch nhiều. Em dùng logsumexp để tính tổng các trọng số phụ của những cụm còn lại trong miền log. Phương trình sau khi đổi biến vẫn tăng đơn điệu.
>
> Em chọn hai đầu sao cho hàm có dấu âm ở một đầu và dương ở đầu kia. Brent giữ nghiệm trong khoảng đó. Nó thử bước nội suy để tiến nhanh và dùng chia đôi khi bước nội suy không phù hợp. Code kiểm tra phần dư sau khi tìm nghiệm, đổi z về q bằng expit, chia phần còn lại cho các cụm khác rồi chuẩn hóa hàng U.

> Trường hợp điểm trùng tâm được xử lý trước: em chia đều độ thuộc giữa các tâm trùng điểm. Bước cập nhật tâm sau đó vẫn là trung bình có trọng số.

**Công thức dự phòng nếu được hỏi về khoảng tìm nghiệm.** Hàm theo logit f(z) có đạo hàm ít nhất bằng s = min(M − 1, M′ − 1) > 0. Code dùng hai đầu ±[|f(0)|/s + 2], nên chúng bao nghiệm với hai dấu trái nhau. Dung sai tuyệt đối mặc định của Brent trong code là 10⁻¹².

**Nếu thầy hỏi kiểm chứng thế nào:** Chỉ kiểm thử `tests/test_paper.py` và `tests/test_numerics.py`. Nói rằng project kiểm tra bảng tham chiếu, điều kiện tối ưu của hàng giám sát, tổng hàng U bằng 1 và các ca khoảng cách hoặc số mũ khó.

### 5:10–6:20 · Chỉ số đánh giá

> Nhóm nội tại chấm hình học. Silhouette đo mức độ một điểm gần cụm của mình. CH so độ phân tán giữa cụm và trong cụm. DB thấp khi cụm gọn so với khoảng cách giữa các tâm. Dunn đo khe nhỏ nhất so với cụm rộng nhất. PBM kết hợp độ gọn và độ tách của tâm.
>
> Nhóm ngoại tại cần nhãn tham chiếu. Jaccard đếm tỷ lệ cặp được cả hai cách chia gom chung trong số các cặp được ít nhất một cách chia gom chung. ARI xét mức độ khớp sau khi hiệu chỉnh mức khớp kỳ vọng ngẫu nhiên. Để so lợi ích của chỉ dẫn, em chấm các thuật toán trên cùng tập điểm bị che nhãn.

### 6:20–8:00 · Kết quả và kết luận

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

### 2:35–3:50 · Dữ liệu có nhãn: chạy Wine và chỉ khả năng che nhãn

**Chọn Wine, chuẩn hóa Z-score và giữ C = 3. Mở Giám sát → Tạo từ nhãn thật. Đặt 15%, Ngẫu nhiên, B = 0,60. Nếu chưa tạo chỉ dẫn, bấm Áp dụng che nhãn. Mở Chỉnh chỉ dẫn rồi bấm Chạy thuật toán.**

> Dashboard có bộ 20 điểm, Iris, Wine và bộ sinh tổng hợp. Wine có 178 mẫu, 13 đặc trưng và 3 lớp tham chiếu. Em chuẩn hóa vì các cột có thang đo khác nhau. Tab Dữ liệu dùng PCA để vẽ hai chiều, còn thuật toán vẫn chạy trên đủ 13 đặc trưng đã chuẩn hóa.
>
> Lúc mới chọn Wine, bảng có 0 chỉ dẫn. Chọn ngẫu nhiên 15% sẽ tiết lộ 27 điểm và giữ nhãn của 151 điểm còn lại để chấm. Tab Chỉnh chỉ dẫn đồng bộ ngay. Nếu em chọn thêm ID trong bộ lọc, dòng đó chỉ hiện để nhập. Điền B hoặc cụm đích mới tạo chỉ dẫn.

### 3:50–4:45 · Đọc benchmark ngay trên màn hình

**Mở So sánh của Wine. Chỉ một cột nội tại và một cột ngoại tại, rồi mở Bảng 6 trong PDF.**

> Đây là một lần chạy với cấu hình đang hiển thị. Em đọc Silhouette càng cao hoặc DB càng thấp để nói về hình học. Em đọc ARI và Jaccard càng cao để nói về mức khớp nhãn. Em kiểm tra xem cột đang chấm toàn bộ hay điểm bị che trước khi đọc số.
>
> Khi kết luận benchmark, em dùng Bảng 6 vì cả năm thuật toán được chấm trên cùng phần bị che qua 30 seed. Bảng có hai cách khởi tạo: tâm ngẫu nhiên cùng seed và tâm căn chỉnh theo trung bình các điểm đã tiết lộ. Với Iris ở kịch bản căn chỉnh, ARI tập bị che của eSFCM là 0,7397 so với 0,7285 của FCM. Với Wine chuẩn hóa, FCM đạt 0,8953 và dẫn về ARI tập bị che trong cả hai kịch bản. Kết luận của em là lợi ích của chỉ dẫn thay đổi theo bộ dữ liệu và cách khởi tạo.

**Nếu được hỏi vì sao không đọc thẳng cột “chưa giám sát” của FCM để kết luận:** FCM không dùng chỉ dẫn nên dashboard có thể chấm cột đó trên cả 178 điểm. Bảng 6 mới đặt FCM và các phương pháp bán giám sát trên cùng 151 điểm bị che cho mỗi lần so Wine.

### 4:45–5:30 · Đổi số cụm: vì sao Jaccard vẫn tính được?

**Ngay sau benchmark Wine**, nếu còn thời gian, đổi **C từ 3 lên 4**, giữ lại cùng bộ chỉ dẫn nếu chạy đối chiếu, rồi chạy lại. Chỉ cột Jaccard. Đọc ví dụ dưới đây kể cả khi bạn giữ nguyên C để tiết kiệm thời gian.

> Wine có 3 lớp gốc, nhưng app vẫn tính Jaccard khi em chọn 4 cụm. Chỉ số hỏi từng cặp điểm có nằm chung nhóm hay không, nên hai cách chia chỉ cần xét cùng các điểm. Ví dụ, nhãn gốc chia AB và CD, còn dự đoán chia A, B và CD. Có hai cặp được ít nhất một cách xếp chung là AB và CD, nhưng chỉ CD được cả hai cách xếp chung. Jaccard bằng một phần hai.
>
> Với Wine, nếu cụm thứ tư chia một lớp gốc thành hai nhóm con, các cặp cùng lớp bị tách sẽ làm giảm mức khớp. Nếu cụm thứ tư trống và phân hoạch giữ nguyên thì Jaccard giữ nguyên. Khi so hai lần chạy, em nhìn cùng tập 151 điểm bị che. Giá trị Jaccard nói về độ khớp với ba lớp gốc; nếu muốn bàn về nhóm con, em xem thêm hình học của các cụm.

### 5:30–7:00 · Dữ liệu tự nhập: gõ điểm và chạy ngay

**Chọn Nhập / chỉnh bảng dữ liệu trực tiếp. Chọn chạy riêng FCM và C = 2. Bỏ tích Dùng cột "label" làm nhãn tham chiếu. Giữ 8 dòng mẫu, thêm dòng cuối với x = 4,2, y = 3,8, để trống label. Nhấn Enter sau mỗi ô rồi bấm Chạy thuật toán. App tự dùng x và y làm đặc trưng.**

> Em nhập thêm một điểm ở khoảng giữa hai nhóm ngay trên dashboard. App dùng hai cột x, y làm đặc trưng. Em chọn không dùng cột nhãn, nên lần chạy này vẫn cho em tâm, bảng U, biểu đồ và các chỉ số hình học. Trong bảng U, em tìm ID 9 để thấy nó được phân bổ độ thuộc thế nào. Với dữ liệu chưa có nhãn tham chiếu, em chưa tính được ARI hay Jaccard.

**Nếu còn thời gian:** Chuyển sang sSFCM (m > 1), vào **Giám sát → Chỉnh chỉ dẫn**, thêm ID 9 → cụm 1 với B = 0,60 rồi chạy lại và kiểm tra U1 ≥ 0,60. Sau đó chỉ nút tải ZIP trong **Kết quả** để lưu dữ liệu, cấu hình và snapshot.

### Phương án thay thế · Chạy Iris hoặc tải file

- **Iris:** Chọn Iris, C = 3, giữ tọa độ gốc, tiết lộ phân tầng 15% với B = 0,60. Dashboard chọn 24/150 điểm và che 126 điểm. Nói rằng Iris có 4 chiều và dùng PCA để vẽ. Dùng kết quả Bảng 6 để đối chiếu với Wine.
- **File có sẵn:** Chọn **Tải file dữ liệu**, tải mẫu CSV Iris trên app rồi nạp lại. Chỉ bốn cột số vào X, chọn cột nhãn riêng và chạy. Nói rằng app nhận CSV, Excel, TSV và JSON, cùng quy trình giám sát và đánh giá như dữ liệu tích hợp.

## Câu hỏi dự phòng

- **Vì sao “tâm cố định” vẫn di chuyển?** Cố định là tọa độ khởi tạo. Thuật toán cập nhật tâm từ vòng 1.
- **Vì sao B bằng 0,6 đảm bảo nhãn đích trong demo?** Cụm đích giữ ít nhất 0,6, còn tổng của các cụm kia tối đa 0,4. M′ trong sSMC-FCM thay đổi hàm mục tiêu và cụm đích vẫn có thể thua.
- **Nếu dữ liệu không có nhãn gốc?** Có thể nhập chỉ dẫn tay và đánh giá hình học. ARI và Jaccard cần nhãn tham chiếu.
- **Có tái hiện hoàn toàn eSFCM không?** Với lambda bằng 1 trên tọa độ gốc, kết quả tính theo công thức công bố khác giá trị trong bảng của bài năm 2009. Báo cáo ghi phần đối chiếu và nguyên nhân chưa xác định.
- **Thầy mở code thì chỉ đâu?** `fit()` là vòng lặp, `update_membership()` tính U, `_center_weights()` tính trọng số kéo tâm và `_ssmc_row()` giải độ thuộc cho một điểm có cụm đích.
- **Nếu demo lỗi:** Mở bảng 20 điểm và ảnh giao diện trong PDF. Giải thích theo thứ tự chọn dữ liệu → nhập chỉ dẫn → chạy → xem vòng lặp → so sánh.

[Báo cáo PDF](reports/Bao_cao_Phan_cum_mo_ban_giam_sat.pdf) · [Slide](reports/Slides_Phan_cum_mo_ban_giam_sat.pptx) · [Hướng dẫn dashboard](docs/HUONG_DAN_SU_DUNG_VA_DEMO.md)
