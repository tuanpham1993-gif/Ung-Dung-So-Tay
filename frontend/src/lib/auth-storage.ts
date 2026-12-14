// Lưu token đăng nhập trên thiết bị (FR-AUTH-02 "nhớ đăng nhập"). Chỉ dùng trong trình duyệt.
const ACCESS = "sotay.access";
const REFRESH = "sotay.refresh";

export type TokenPair = {
  access_token: string;
  refresh_token: string;
  must_change_password: boolean;
};

export function getAccessToken(): string | null {
  return typeof window === "undefined" ? null : window.localStorage.getItem(ACCESS);
}

export function saveTokens(tokens: TokenPair): void {
  window.localStorage.setItem(ACCESS, tokens.access_token);
  window.localStorage.setItem(REFRESH, tokens.refresh_token);
}

export function clearTokens(): void {
  window.localStorage.removeItem(ACCESS);
  window.localStorage.removeItem(REFRESH);
}
