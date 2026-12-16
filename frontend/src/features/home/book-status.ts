// Sổ tay cho thuê dẫn đi đâu và ghi trạng thái gì, theo tình trạng nhà và vai trò.
export type RentalState = { setupCompleted: boolean; isOwner: boolean } | null;

export type RentalLink = { href: string; status: string; action: string; pending: boolean };

export function rentalLink(state: RentalState): RentalLink {
  if (state === null) return { href: "/chu-nha/cho-thue", status: "", action: "Mở sổ", pending: false };
  if (state.setupCompleted)
    return { href: "/chu-nha/cho-thue", status: "Nhà đã sẵn sàng", action: "Mở sổ", pending: false };
  if (!state.isOwner)
    return { href: "/chu-nha/cho-thue", status: "Chủ nhà đang thiết lập", action: "Mở sổ", pending: true };
  return { href: "/chu-nha/thiet-lap", status: "Chưa đăng ký nhà", action: "Bắt đầu", pending: true };
}

// "Phạm Văn Tuấn" → "Tuấn": người Việt gọi nhau bằng tên, là chữ cuối.
export function givenName(displayName: string): string {
  const parts = displayName.trim().split(/\s+/);
  return parts[parts.length - 1] ?? "";
}
