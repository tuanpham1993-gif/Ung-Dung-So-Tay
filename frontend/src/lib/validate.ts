// Kiểm tra ô bắt buộc phía giao diện để báo lỗi ngay, đỡ một lượt gọi máy chủ.
// Máy chủ vẫn kiểm tra lại: đây chỉ giúp người dùng, không thay được kiểm tra ở server.
export type Errors = Record<string, string>;

/** "Vui lòng nhập tên nhà" */
export const needed = (label: string): string => `Vui lòng nhập ${label.charAt(0).toLowerCase()}${label.slice(1)}`;

/** Ô trống (chỉ có khoảng trắng cũng tính là trống) trong `fields` → lỗi "Vui lòng nhập ...". */
export function requireFields(values: Record<string, string>, fields: Record<string, string>): Errors {
  const errors: Errors = {};
  for (const [key, label] of Object.entries(fields)) {
    if (!(values[key] ?? "").trim()) errors[key] = needed(label);
  }
  return errors;
}

/** Đưa con trỏ tới ô lỗi đầu tiên sau khi giao diện vẽ lại. */
export function focusFirstError(): void {
  requestAnimationFrame(() => document.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus());
}
