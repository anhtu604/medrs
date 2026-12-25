# Tài liệu có thật và đúng định danh không

Làm trước khi kiểm trung thực. Bước này chỉ trả lời: bài có tồn tại không, DOI/PMID có đúng là bài đó không, bài có bị rút không. Nó không nói nguồn có đỡ câu văn hay không.

```text
python scripts/reference_check.py ban-thao.docx
python scripts/reference_check.py ban-thao.docx --online
python scripts/reference_check.py danh-muc.json --online --search
```

Nhận .docx có đề mục "Tài liệu tham khảo", tệp .txt/.md mỗi dòng một tài liệu, hoặc CSL-JSON từ Zotero.

## Dữ liệu ra ngoài

Mặc định không gửi gì. `--online` gửi DOI/PMID tới Crossref, doi.org, PubMed. `--search` gửi thêm nguyên dòng tham khảo không có định danh. Chỉ thêm hai cờ này khi tác giả đồng ý; danh mục của bản thảo chưa công bố cũng là thông tin của tác giả. Văn xuôi bản thảo không bao giờ được gửi.

## Đọc kết quả

| Trạng thái | Việc làm |
|---|---|
| IDENTIFIER_NOT_REGISTERED, IDENTIFIER_POINTS_ELSEWHERE | Chặn: tìm bài gốc; sửa định danh hoặc bỏ trích dẫn |
| Có thông báo retraction, withdrawal, expression_of_concern | Chặn: đọc thông báo; tác giả quyết định thay, bỏ hoặc nêu rõ là bài đã rút |
| DETAILS_DIFFER | Sửa năm hoặc tác giả theo bản gốc |
| REVIEW | Người đối chiếu nhan đề; thường gặp khi nhan đề đã dịch |
| NO_CONFIDENT_RECORD, NO_IDENTIFIER, REGISTERED_ELSEWHERE | Tác giả đưa bản gốc hoặc đường dẫn |
| UNREACHABLE, NOT_CHECKED | Chưa kiểm; không báo là đạt, không báo là giả |

Nhiều tạp chí, luận văn và văn bản Việt Nam không có trong các cơ quan này. Không tìm thấy **không** phải bằng chứng tài liệu là giả. Chỉ gọi là "không tồn tại" khi chính định danh không được đăng ký.

`NONE_LISTED` nghĩa là cơ quan đó chưa ghi thông báo nào, không phải chứng nhận bài an toàn. Host không có mạng: chạy ngoại tuyến để lấy danh sách định danh, giao tác giả tự tra và ghi `NOT_CHECKED`.
