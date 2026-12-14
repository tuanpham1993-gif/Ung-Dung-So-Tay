// Gọi API backend. Phụ trách: Lợi. Tuấn bổ sung: gắn token đăng nhập, ApiError có mã lỗi và thông báo tiếng Việt từ máy chủ.
import { getAccessToken } from "@/lib/auth-storage";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

// Tên ô hiển thị trong thông báo lỗi 422 (Pydantic) của FastAPI.
const FIELD_LABELS: Record<string, string> = {
  login: "Tên đăng nhập",
  username: "Tên đăng nhập",
  password: "Mật khẩu",
  current_password: "Mật khẩu hiện tại",
  new_password: "Mật khẩu mới",
  display_name: "Tên hiển thị",
  household_name: "Tên nhà",
  phone: "Số điện thoại",
  email: "Email",
};

type ValidationItem = { loc?: (string | number)[]; type?: string; msg?: string; ctx?: Record<string, unknown> };

// 422: {"detail": [{"loc": ["body","password"], "type": "string_too_short", "ctx": {"min_length": 8}}]}
function validationMessage(items: ValidationItem[]): string {
  const item = items[0];
  const field = String(item?.loc?.[item.loc.length - 1] ?? "");
  const label = FIELD_LABELS[field] ?? "Dữ liệu";
  if (item?.type === "string_too_short") return `${label} cần ít nhất ${item.ctx?.min_length ?? 1} ký tự`;
  if (item?.type === "string_too_long") return `${label} tối đa ${item.ctx?.max_length} ký tự`;
  if (item?.type === "missing") return `Thiếu ${label.toLowerCase()}`;
  return `${label} chưa hợp lệ`;
}

async function errorMessage(res: Response): Promise<string> {
  try {
    const body = await res.json();
    if (typeof body.detail === "string") return body.detail;
    if (Array.isArray(body.detail)) return validationMessage(body.detail);
  } catch {
    // không phải JSON
  }
  if (res.status >= 500) return "Máy chủ tạm thời không phục vụ, vui lòng thử lại sau";
  return `Lỗi ${res.status}`;
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getAccessToken();
  const res = await fetch(`${BASE}/api/v1${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init.headers ?? {}),
    },
  });
  if (!res.ok) throw new ApiError(res.status, await errorMessage(res));
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}
