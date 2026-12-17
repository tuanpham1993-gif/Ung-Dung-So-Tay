---
name: "sotay-auth-permission"
description: "Phát triển và bảo trì xác thực, tài khoản, phân quyền và cách ly dữ liệu theo hộ cho dự án Sổ tay tài chính gia đình (FastAPI). Dùng khi làm đăng ký, đăng nhập, cấp tài khoản phòng, kiểm tra quyền API."
---

# Xác thực và phân quyền — Sổ tay tài chính gia đình

Tài liệu: `docs/SRS.md`, `docs/BA.md`. Luật chung của dự án: `AGENTS.md` (ưu tiên hơn skill này nếu khác nhau).

Phạm vi: SRS 3.1 (FR-AUTH-01..05), SRS mục 4, BR-10, NFR-04. Không tự ý sửa module hóa đơn, chi tiêu, gói ngoài phần gọi kiểm tra quyền.

## Kiến trúc
Router → Service → Repository → Model. Router chỉ nhận/trả Pydantic schema và gọi dependency kiểm tra quyền; logic ở Service; truy vấn ở Repository.

## Vai trò
- **Chủ nhà** (`membership.role = owner`): toàn quyền trong hộ.
- **Người nhà** (`role = family`): xem mọi thứ của hộ; sửa khi `can_edit = true`.
- **Người thuê**: tài khoản gắn lượt thuê đang hiệu lực; chỉ phòng mình và sổ chi tiêu riêng.
- **Quản trị hệ thống**: cờ trên `users`, tách khỏi quyền trong hộ. Chỉ xem thông tin gói và tài khoản; không đọc sổ chi tiêu, hóa đơn của hộ khác. Một người có thể vừa là quản trị vừa là người nhà của một hộ; quyền trong hộ lấy từ membership, không từ cờ quản trị.

Nhà mẫu: ba, mẹ là chủ nhà; em gái (P8) là người nhà có `can_edit = true`; người làm app (P10) là quản trị hệ thống và người nhà; người thuê chỉ xem.

## Yêu cầu chức năng
- FR-AUTH-01: chủ nhà đăng ký hộ bằng số điện thoại hoặc email + mật khẩu; tạo đồng thời household, membership(owner) và gọi service gói để mở dùng thử 1 tháng gói Tiện lợi.
- FR-AUTH-02: đăng nhập, đăng xuất, nhớ đăng nhập (access token ngắn hạn + refresh token thu hồi được).
- FR-AUTH-03: chủ nhà cấp tài khoản cho người nhà và từng phòng (tên đăng nhập + mật khẩu tạm, ví dụ `p1.long`).
- FR-AUTH-04: cờ `must_change_password`; mọi API khác trả 403 cho tới khi đổi mật khẩu. Chủ nhà đặt lại được mật khẩu tài khoản phòng.
- FR-AUTH-05: khi trả phòng, khóa tài khoản người thuê, giữ lịch sử hóa đơn.

## Bảo mật (NFR-04)
- Băm mật khẩu bằng Argon2 hoặc bcrypt; không log mật khẩu, token.
- Khóa tạm sau 5 lần đăng nhập sai liên tiếp.
- Token có hạn; đăng xuất thu hồi refresh token.

## Ma trận quyền (SRS mục 4)
| Chức năng | Chủ nhà | Người nhà | Người thuê | Quản trị |
|---|---|---|---|---|
| Thiết lập nhà, bảng phí, đồng hồ, loại xe | Có | Khi `can_edit` | Không | Không |
| Nhập chỉ số, hóa đơn điện lực, tạo/gửi hóa đơn | Có | Khi `can_edit` | Không | Không |
| Xem tất cả phòng | Có | Có | Không | Không |
| Xem hóa đơn, cọc, hợp đồng | Có | Có | Chỉ phòng mình | Không |
| Ghi nhận tiền mặt | Có | Khi `can_edit` | Không | Không |
| Tất toán trả phòng, hoàn cọc, du di | Có | Khi `can_edit` | Không | Không |
| Sổ chi tiêu của hộ | Có | Có | Không | Không |
| Sổ chi tiêu riêng người thuê | Không | Không | Chỉ chủ sổ | Không |
| Cấp/khóa/đặt lại tài khoản phòng | Có | Không | Không | Chỉ khóa khi vi phạm |
| Mua, gia hạn gói | Có | Không | Không | Kích hoạt tay |

## Quy tắc kỹ thuật bắt buộc
- Kiểm tra quyền **ở máy chủ** cho mọi endpoint qua dependency dùng chung (ví dụ `require_household_role(...)`, `require_can_edit`, `require_room_access(room_id)`). Ẩn nút trên giao diện không phải phân quyền.
- Mọi truy vấn nghiệp vụ lọc theo `household_id` lấy từ membership của người gọi — không tin `household_id` từ client.
- Người thuê chỉ truy vấn theo `room_id` của lượt thuê đang hiệu lực.
- Quyền xem sổ chi tiêu theo chủ sở hữu sổ, không suy ra từ vai trò chủ nhà hay cờ quản trị (BR-10).
- Truy cập tài nguyên của hộ hoặc phòng khác trả 404.
- Ghi audit log mọi thay đổi phân quyền, cấp/khóa tài khoản (NFR-07).

## Kiểm thử bắt buộc
- `p1.long` gọi API hóa đơn của Phòng 2 → bị từ chối.
- Người nhà không có `can_edit` gọi API tạo hóa đơn → 403; em gái (có `can_edit`) → được.
- Quản trị hệ thống đọc sổ chi tiêu của hộ khác → bị từ chối.
- Chủ nhà hộ A đọc dữ liệu hộ B → 404.
- Đăng nhập sai 5 lần → khóa tạm.
- Tài khoản đã khóa khi trả phòng không đăng nhập được, lịch sử hóa đơn vẫn còn.