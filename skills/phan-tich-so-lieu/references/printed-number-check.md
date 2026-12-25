# Kiểm số đã in

Chạy trên bản thảo gần cuối, trước vòng 1 của `tu-phan-bien`, hoặc trên bài báo đang trích xuất:

```text
python scripts/consistency_check.py document ban-thao.docx
python scripts/consistency_check.py grim 3.47 25
```

Nhận .docx, .md, .txt; đọc cả dấu phẩy và dấu chấm thập phân. Chạy trên máy, không gửi gì ra ngoài. Mã thoát 1 khi có mâu thuẫn.

## Kiểm gì

- n (%) với mẫu số của cột, của hàng, dòng Tổng hoặc cỡ mẫu trong tên bảng; bảng tính % theo hàng.
- Ước lượng nằm trong khoảng tin cậy; cận đúng thứ tự; khoảng tin cậy và p không cho kết luận trái nhau.
- p tính lại từ z, t(df), χ²(df), F(df1, df2) khi bản thảo có in đủ.
- `p = 0,000`, p lớn hơn 1.
- `grim`: trung bình của điểm số nguyên có khả thi với cỡ mẫu không.

## Đọc kết quả

| Trạng thái | Nghĩa | Việc làm |
|---|---|---|
| INCONSISTENT | Các số đã in không thể cùng đúng theo mọi cách đọc đã thử | Mở output gốc, sửa đúng chỗ sai |
| UNRESOLVED | Có cách giải thích khác: mẫu số khác, thiếu số liệu, làm tròn hai lần, kiểm định khác | Xác nhận rồi ghi rõ trong bảng hoặc chú thích |
| NO_CONFLICT_FOUND | Không thấy mâu thuẫn ở những phép kiểm được | Vẫn đối chiếu với output gốc |
| NOTHING_TESTABLE | Không có số nào kiểm được | Không báo là đạt |

Không tự sửa số trong bản thảo theo số tính lại: lỗi có thể nằm ở tử số, mẫu số hoặc tỷ lệ. Tìm output gốc rồi sửa ở nguồn và mọi chỗ lặp lại.

Công cụ không đọc hình, bảng dạng ảnh hay chú thích cuối trang, và có thể đọc nhầm bảng trình bày lạ. Mỗi phát hiện phải được người đọc mở đúng ô để xem trước khi báo tác giả. Với bài của người khác, mô tả con số không khớp; không suy ra gian lận.
