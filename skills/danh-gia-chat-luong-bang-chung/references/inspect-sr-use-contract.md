# INSPECT-SR: thử nghiệm này có đáng tin không

Dùng cho thử nghiệm ngẫu nhiên đang xét đưa vào tổng quan hệ thống. RoB 2 hỏi thiết kế có gây sai lệch không và mặc định số liệu có thật; INSPECT-SR hỏi chính số liệu có đáng tin không. Hai công cụ không thay nhau. Không dùng cho nghiên cứu quan sát.

Đọc `../../../coverage/inspect-sr-2025-preprint.yaml` để biết 21 điểm kiểm. Bản đồ này lấy từ **bản tiền ấn phẩm** 2025. Bản chính thức (BMJ 2026;394:e100611) và đính chính (BMJ 2026;395:e101727) chưa đọc được. Trước khi trả lời, tải bản chính thức và hướng dẫn tại https://osf.io/b74wj; nếu khác bản đồ thì theo bản chính thức. Chưa có bản chính thức thì trả `OFFICIAL_TOOL_REQUIRED` và chỉ dùng bản đồ để chuẩn bị tài liệu.

## Cách làm

1. Làm trước khi trích xuất số liệu và trước RoB 2. Hai người đánh giá độc lập rồi thống nhất.
2. Mỗi điểm trả lời Có / Không / Không rõ / Không áp dụng; "Có" nghĩa là có khả năng có vấn đề. Kèm vị trí hoặc đường tra cứu cho từng câu trả lời.
3. Phán định từng miền rồi toàn bộ: không, có, hoặc quan ngại nghiêm trọng. Mức chung không nhẹ hơn miền nặng nhất. Không cộng điểm.
4. Quan ngại nghiêm trọng: thường loại khỏi tổng hợp. Có quan ngại: phân tích độ nhạy. Quy tắc này phải nằm trong đề cương trước khi xem kết quả.

## Phần máy hỗ trợ được

| Điểm | Công cụ | Giới hạn |
|---|---|---|
| 1.1, 1.2 | `../../quan-ly-trich-dan/scripts/reference_check.py --online` | Không thấy thông báo không có nghĩa là không có vấn đề |
| 4.4, 4.6, 4.9 | `../../phan-tich-so-lieu/scripts/consistency_check.py document` | Chỉ kiểm số học trên số đã in |
| 4.8 | `consistency_check.py grim MEAN N` | Chỉ cho trung bình của điểm số nguyên; chưa kiểm phương sai |

Các điểm còn lại cần người đọc. Kết quả máy là gợi ý, không phải câu trả lời.

## Cách viết

Đây là đánh giá có nên dùng số liệu hay không, không phải kết luận gian lận. Viết "không thể xác minh", "hai con số không khớp"; không suy đoán động cơ. Nêu khả năng lỗi in và liên hệ tác giả nghiên cứu khi cần. Báo cáo số thử nghiệm bị loại và kết quả khi giữ lại chúng.
