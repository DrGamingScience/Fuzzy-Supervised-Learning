# AUD-001 · Rà soát báo cáo trước khi nộp

Ngày 21/12/2026. Bản đối chiếu trên main tại 9c30f39, 17 trang kể cả bìa. Số trang dưới đây theo chân trang bản cũ. Giữ nguyên hai thư mục chưa theo dõi scripts/ và src/fuzzy_supervised_learning.egg-info/.

## Kế hoạch và tiêu chí

Một nhiệm vụ theo yêu cầu chỉnh sửa sau đánh giá. Thực hiện tuần tự trong src/algorithms.py, tests/test_numerics.py, tests/test_server.py, nguồn TeX và PDF chính, sau đó ghi checkpoint. Không đổi định nghĩa thuật toán, tập dữ liệu hay phạm vi sản phẩm. Baseline Python 3.11.9, NumPy 2.3.5, SciPy 1.16.3, Streamlit 1.51.0, MiKTeX 25.12. Lệnh python -m pytest tests/test_numerics.py tests/test_paper.py đạt 24/24 dù phản ví dụ Brent vẫn lỗi.

Nghiệm thu bằng kiểm tra KKT độc lập ở phản ví dụ, chạy python -m pytest, kiểm tra lặp lại tests/test_server.py, đối chiếu 600 dòng bằng reports.table6.measurements(), biên dịch XeLaTeX hai lượt, xem trang PDF và kiểm tra git diff --check. Ghi kết quả thực tế trong progress.md.

## Đánh giá bản gốc

Điểm tham khảo 8,4/10, độc lập với kết quả nghiệm thu dự án. Phần 2.2 đã có phương pháp và thủ tục như đề nghị của giảng viên. Hình 5–10 bao quát nhập liệu, giám sát, kết quả và đánh giá. Chưa xác nhận thao tác trực tiếp của giảng viên trên máy khác.

| Tiêu chí | Điểm | Căn cứ |
|---|---:|---|
| Khoa học | 2,50/3 | Đúng công thức chính và đổi biến. Khoảng Brent có phản ví dụ. |
| Cài đặt | 1,30/1,5 | Có SLSQP, lịch sử cùng trạng thái, thiếu kiểm tra số mũ lớn. |
| Thực nghiệm | 1,65/2 | Bảng 4 và 6 tái lập được. Mục 5.3 trộn cấu hình. |
| Trình bày | 1,25/1,5 | Bố cục thống nhất, ảnh nhỏ, sai tác giả [1]. |
| Demo | 0,90/1 | AppTest bao phủ luồng chính. Kiểm tra dừng server từng thất bại. |
| Phản biện | 0,80/1 | Nhận biết hạn chế nhãn cứng, một số diễn giải nhân quả quá mạnh. |

## Phát hiện và hướng xử lý

1. **Trang 4, (12)–(13), Thủ tục 1.** Với M=2, M′=50, khoảng cách bình phương (1,25), đích 1, hằng số bằng 0 nhưng f(2)≈−4,09. Brent báo hai đầu cùng dấu. Dùng |f(0)| chia cho cận dưới đạo hàm, thêm biên an toàn và kiểm tra phương trình 50q⁴⁹=50(1−q).
2. **Trang 2–3.** Nêu mục tiêu FCM, miền U≥B của Endo, vai trò phần dư và entropy. Tách nghiệm nội duy nhất theo hàng khỏi trường hợp trùng tâm và bài toán đồng thời.
3. **Trang 7, Bảng 3.** Với Case 1 của Endo, thay tâm Table V vào (14) cho 1,13×10⁻²¹, chạy hội tụ cho 1,45×10⁻³³. Table IV ghi 0,24. Chưa xác định nguyên nhân. Chênh lệch 9,08 và 9,0174 vượt sai số làm tròn. ID 17,19 của Khang Table 3 cho 0,104520 khi thế tâm công bố, khác 0,11.
4. **Trang 8–10.** B=0,6 tự bảo đảm nhãn đích với hai cụm. FCM đã phân đúng 18 điểm còn lại theo quy ước. Khoảng 9,11–76,55 thuộc B=0,6 trong khi tâm đang xét thuộc B=0,3. Giữ một cấu hình xuyên suốt. Bỏ các cột N=500 thiếu thông tin tái lập. Hoán vị tên cụm bảo toàn ARI.
5. **Trang 13–15.** Bảng 6 tái lập 600 dòng ở bản gốc. Độ lệch tuyệt đối tối đa 1,42×10⁻¹⁴. Silhouette dùng toàn bộ X. Accuracy dùng nhãn bị che khi gióng nên chỉ là hậu kiểm. Iris có 18/30 seed eSFCM thắng FCM ở mỗi kịch bản. Phân biệt đánh giá trên tập cố định và dự đoán mẫu mới.
6. **Trang 16, [1].** Trang đầu bài gốc ghi Y. Hamasuna và M. Yamashiro. Sửa danh sách tác giả. Giảm tuyên bố tái hiện toàn bộ và lời quảng bá ở bìa, trang 1, kết luận.
7. **Demo.** Một lần chạy bản sao ghi nhận 154/155 test, HTTP thành công nhưng cổng còn nhận kết nối ngay sau khi kết thúc tiến trình. Kiểm tra sau đó chỉ thấy TIME_WAIT. Chưa chứng minh lỗi ứng dụng. Kiểm tra cả tiến trình con Windows và điều kiện đóng cổng thực tế.

Các đề xuất thêm chỉ số mờ, khảo sát tỷ lệ tiết lộ và nhãn nhiễu thuộc hướng mở rộng. Không dùng điểm dự kiến sau sửa làm bằng chứng nghiệm thu.
