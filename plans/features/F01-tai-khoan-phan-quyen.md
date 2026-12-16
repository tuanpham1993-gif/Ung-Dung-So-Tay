# F01 – Tài khoản và phân quyền

| | |
|---|---|
| Người làm | Tuấn |
| Nhánh | `feature/f01-tai-khoan-phan-quyen` (tách từ `develop`, PR vào `develop`) |
| Đợt | 1 (xem `docs/PHAN-CONG.md` mục 3) |
| Trạng thái | Đang làm |
| Yêu cầu | FR-AUTH-01..05; SRS mục 4 (phân quyền); NFR-04, NFR-07 |
| Quy tắc nghiệp vụ | BR-23 (quản trị không xem dữ liệu hộ) |
| Skill gợi ý | sotay-auth-permission |

## Mục tiêu
Chủ nhà đăng ký hộ, đăng nhập, cấp tài khoản cho người nhà và phòng; mọi API kiểm tra quyền ở máy chủ và lọc theo household_id.

## Công việc
Người làm tính năng tự tick trong PR của mình.

### Database
- [x] Migration nền 0001: households, users, memberships, audit_logs
- [ ] Cột/bảng khóa tài khoản người thuê khi trả phòng (FR-AUTH-05), sau khi có bảng tenancies

### Backend
- [x] FR-AUTH-01 đăng ký hộ (tạo user, household, membership owner)
- [x] FR-AUTH-02 đăng nhập, refresh, đăng xuất; khóa tạm sau 5 lần sai (NFR-04)
- [x] FR-AUTH-03 cấp tài khoản người nhà + mật khẩu tạm; bật/tắt quyền sửa
- [x] FR-AUTH-04 đổi mật khẩu lần đầu, gỡ cờ must_change_password
- [x] Dependency phân quyền trong api/deps.py
- [ ] FR-AUTH-03 phần phòng: cấp tài khoản cho từng phòng (cần F03)
- [ ] FR-AUTH-04 phần chủ nhà đặt lại mật khẩu phòng (cần F03)
- [ ] FR-AUTH-05 khóa tài khoản người thuê khi trả phòng, giữ lịch sử (cần F03)
- [ ] `require_room_access`, `require_system_admin` (điểm nối cho tính năng khác)

### Frontend
- [x] Màn đăng nhập, đăng ký chủ nhà, đổi mật khẩu
- [x] RoleGuard + layout chặn theo vai trò cho /chu-nha, /nguoi-thue, /quan-tri
- [x] Ô mật khẩu hiện/ẩn, cảnh báo Caps Lock; hiện lỗi 422 bằng tiếng Việt
- [ ] Màn quản lý thành viên: cấp người nhà, bật/tắt quyền sửa
- [ ] Màn cấp, khóa, đặt lại mật khẩu tài khoản phòng (cần F03)

### Test
- [x] Test API auth với fake repository
- [x] Test tích hợp auth trên Postgres thật
- [ ] Test cách ly dữ liệu: p1.long chỉ xem được Phòng 1, gọi phòng khác bị từ chối

## Điểm nối với tính năng khác
Cung cấp cho tính năng khác: `get_current_user`, `require_household_member`, `require_can_edit`, `require_room_access`, `require_system_admin`.

## Tiêu chí nghiệm thu (SRS mục 7)
- [ ] Tài khoản p1.long chỉ xem được Phòng 1; gọi API sang phòng khác bị từ chối
- [ ] Tài khoản chủ nhà gọi API trang quản trị bị từ chối

## Ghi chú
Quên mật khẩu qua email chưa có trong SRS/BA và chưa làm (đã bàn, để tính lại sau). Mã nguồn tham khảo ở dự án EduMentor.
