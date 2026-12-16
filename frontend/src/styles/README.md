# CSS của frontend — hai loại, đặt đúng chỗ

| Loại | Đặt ở đâu | Cách nạp |
|---|---|---|
| **Dùng chung** (từ 2 tính năng trở lên) | `src/styles/` | `styles/index.css` `@import` các file; `app/layout.tsx` import một lần |
| **Riêng một tính năng** | `src/features/<tính-năng>/styles/<Tên>.module.css` | tự nạp khi component `import styles from "../styles/<Tên>.module.css"` |

## src/styles/
- `index.css`: chỉ chứa `@import`, đúng thứ tự.
- `tokens.css`: màu, bo góc, bóng (đổi giao diện sửa ở đây). Hai lớp: màu gốc và vai trò; component chỉ dùng vai trò. Ghi chú độ tương phản đặt cạnh từng màu.
- `base.css`: nền, chữ gốc, focus. Chữ thân ≥ 16px.
- `buttons.css`: `.btn` (nút viền), `.btn-primary` (việc chính), `.btn-ghost`, `.btn-danger`, `.btn-lg`, `.btn-block`, `.icon-btn` (nút biểu tượng 44px, cần `aria-label`), `.link`.
- `forms.css`: `.field`, `.field-label`, `.input`, `.field-hint`.
- `surfaces.css`: `.card`, `.alert-error`, `.page-bg`, `.page-title`, `.eyebrow`, `.icon-tile`. Chữ phụ dùng Tailwind `text-muted`.
- `layout.css`: `.container-narrow`, `.stack`, `.safe-top`.

Màu nhấn (`--accent`, cam san hô) không dùng làm chữ trên nền sáng; chữ màu nhấn dùng `--accent-text`.

## Quy tắc
- CSS của tính năng nào để trong thư mục tính năng đó, không bỏ vào `src/styles/`.
- Class dùng chung đặt trong `@layer components` để Tailwind utility vẫn ghi đè được.
- Không ghi màu hoặc cỡ chữ cố định trong TSX; dùng class hoặc biến trong `tokens.css`.
