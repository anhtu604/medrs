# Định tuyến chuẩn báo cáo

Chuẩn báo cáo được chọn theo **thiết kế nghiên cứu**, không theo loại tài liệu. Một luận văn và một bài báo cùng thiết kế thì dùng cùng chuẩn.

## Manifest sẵn có

| Thiết kế | Manifest | Số mục | Phiên bản |
|---|---|---|---|
| Thử nghiệm lâm sàng ngẫu nhiên | `../../coverage/consort-2025.yaml` | 42 | CONSORT 2025, thay thế CONSORT 2010 |
| Đề cương thử nghiệm lâm sàng | `../../coverage/spirit-2025.yaml` | 53 | SPIRIT 2025, thay thế SPIRIT 2013 |
| Nghiên cứu quan sát (thuần tập, bệnh–chứng, cắt ngang) | `../../coverage/strobe-2007.yaml` | 34 | STROBE 2007 |
| Tổng quan hệ thống và phân tích gộp | `../../coverage/prisma-2020.yaml` | 42 | PRISMA 2020 |
| Tổng quan phạm vi / scoping review | `../../coverage/prisma-scr-2018.yaml` | 22 | PRISMA-ScR 2018; phải đọc bản gốc khi kiểm |
| Nghiên cứu dữ liệu y tế thường quy | `../../coverage/record-2015.yaml` | 13 | RECORD 2015 bổ sung STROBE |
| Nghiên cứu khảo sát | `../../coverage/cross-2021.yaml` | 40 | CROSS 2021, Supplement 3 |
| Khảo sát trực tuyến | `../../coverage/cherries-2004-corrected-2012.yaml` | 30 | CHERRIES hiệu chỉnh 2012; khóa nội bộ, cần bổ sung bản gốc đúng hash |
| Định tính ngoài phạm vi COREQ | `../../coverage/srqr-2014.yaml` | 21 | SRQR 2014 |
| Cải tiến chất lượng chăm sóc | `../../coverage/squire-2-2015.yaml` | 40 | SQUIRE 2.0, 18 mục chính |
| Mô hình tiên lượng hoặc chẩn đoán lâm sàng | `../../coverage/tripod-ai-2024.yaml` | 52 | TRIPOD+AI 2024, thay thế TRIPOD 2015 |
| Nghiên cứu độ chính xác chẩn đoán | `../../coverage/stard-2015.yaml` | 34 | STARD 2015 |
| Nghiên cứu định tính phỏng vấn hoặc nhóm trọng tâm | `../../coverage/coreq-2007.yaml` | 32 | COREQ 2007 |
| Báo cáo ca bệnh | `../../coverage/care-2013.yaml` | 13 | CARE 2013 |
| Đề cương tổng quan hệ thống | `../../coverage/prisma-p-2015.yaml` | 26 | PRISMA-P 2015 |
| Đánh giá kinh tế y tế | `../../coverage/cheers-2022.yaml` | 28 | CHEERS 2022, thay thế CHEERS 2013 |
| Nghiên cứu trên động vật | `../../coverage/arrive-2-0.yaml` | 21 | ARRIVE 2.0, thay thế ARRIVE 2010 |
| Có dùng AI tạo sinh khi làm hoặc viết nghiên cứu | `../../coverage/gamer-2025.yaml` | 9 | GAMER 2025; dùng thêm bên cạnh chuẩn theo thiết kế |

Số mục tính cả phụ mục chữ cái. Danh sách định danh chuẩn nằm ở `expected_ids` của từng manifest và là nguồn duy nhất; không tự thêm, bớt hay đổi tên mục.

Các manifest mang mức độ chi tiết khác nhau vì giấy phép nguồn khác nhau. CONSORT, SPIRIT, STROBE, PRISMA, PRISMA-P, TRIPOD+AI, STARD, CHEERS giữ nguyên văn mục theo giấy phép CC BY, và ARRIVE theo miễn trừ CC0. Riêng COREQ, CARE và GAMER chỉ mã hóa định danh cùng tên mục, với câu lệnh vận hành viết độc lập, vì bản gốc lần lượt là tài liệu đóng, cấm tạo bản phái sinh, và chưa xác nhận được điều kiện dùng lại. Khi cần đối chiếu chính xác nguyên văn của ba chuẩn này, hướng tác giả tới bản chính thức.

## Khi không có manifest phù hợp

Nhiều thiết kế vẫn chưa có manifest: thử nghiệm theo cụm, nghiên cứu không thua kém hoặc tương đương, nghiên cứu độ tin cậy và thỏa thuận đo lường, đánh giá công nghệ y tế mô phỏng, nghiên cứu về chính mô hình ngôn ngữ lớn (TRIPOD-LLM), nghiên cứu chatbot tư vấn sức khỏe (CHART). GAMER không thay hai chuẩn sau: nó chỉ nói về AI như công cụ làm nghiên cứu.

Trả `GUIDELINE_UNAVAILABLE` kèm tên chuẩn phù hợp và lý do chưa mã hóa. Nêu rằng tác giả vẫn nên đối chiếu bản chính thức. Không thay bằng chuẩn gần đúng và không tự liệt kê mục từ trí nhớ.

## Thiết kế chưa rõ

Trả `DESIGN_REQUIRED` khi chưa xác định được: có phân bổ ngẫu nhiên hay không, chiều thời gian, đơn vị phân bổ, và bản thảo là nghiên cứu gốc hay tổng hợp bằng chứng. Hỏi đúng những điểm đó, từng câu một.

Nhãn tác giả tự đặt không quyết định chuẩn. Một bản thảo tự gọi là "nghiên cứu thuần tập" nhưng phân bổ can thiệp theo ngẫu nhiên thì dùng CONSORT.

## Nhiều cấu phần

Bản thảo có nhiều cấu phần thì mỗi cấu phần đối chiếu chuẩn riêng, và kết quả tách theo cấu phần. Ví dụ thường gặp ở luận văn: một tổng quan hệ thống ở chương tổng quan và một nghiên cứu quan sát ở chương kết quả.

Mục đánh dấu `design_specific` trong manifest STROBE là mục phải báo cáo riêng cho từng nhóm, ví dụ nhóm phơi nhiễm và không phơi nhiễm. Trường `applies_to` trong manifest TRIPOD+AI cho biết mục áp dụng cho giai đoạn xây dựng mô hình, giai đoạn đánh giá, hay cả hai.
