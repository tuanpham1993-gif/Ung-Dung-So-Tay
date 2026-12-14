// Gọi API tài khoản (FR-AUTH-02, FR-AUTH-04). Phụ trách: Tuấn.
import { api } from "@/lib/api";
import { clearTokens, saveTokens, type TokenPair } from "@/lib/auth-storage";

export type Me = {
  id: number;
  display_name: string;
  is_system_admin: boolean;
  must_change_password: boolean;
  memberships: { household_id: number; role: "owner" | "family"; can_edit: boolean }[];
};

export async function login(loginName: string, password: string): Promise<TokenPair> {
  const tokens = await api<TokenPair>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ login: loginName, password }),
  });
  saveTokens(tokens);
  return tokens;
}

export type RegisterInput = {
  household_name: string;
  display_name: string;
  phone: string | null;
  email: string | null;
  password: string;
};

export async function register(input: RegisterInput): Promise<TokenPair> {
  const tokens = await api<TokenPair>("/auth/register", { method: "POST", body: JSON.stringify(input) });
  saveTokens(tokens);
  return tokens;
}

export async function changePassword(currentPassword: string, newPassword: string): Promise<TokenPair> {
  const tokens = await api<TokenPair>("/auth/change-password", {
    method: "POST",
    body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
  });
  saveTokens(tokens);
  return tokens;
}

export function getMe(): Promise<Me> {
  return api<Me>("/auth/me");
}

export async function logout(): Promise<void> {
  try {
    await api<void>("/auth/logout", { method: "POST" });
  } finally {
    clearTokens();
  }
}

/** Trang chính theo vai trò: chủ nhà/người nhà → /chu-nha, quản trị → /quan-tri, còn lại là người thuê. */
export function homePathFor(me: Me): string {
  if (me.memberships.length > 0) return "/chu-nha";
  if (me.is_system_admin) return "/quan-tri";
  return "/nguoi-thue";
}
