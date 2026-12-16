// Bỏ dấu tiếng Việt, chữ thường: để gõ "ben thanh" vẫn tìm ra "Phường Bến Thành". Khớp dia_gioi.fold ở backend.
export function fold(text: string): string {
  return text.replace(/đ/g, "d").replace(/Đ/g, "D").normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
}
