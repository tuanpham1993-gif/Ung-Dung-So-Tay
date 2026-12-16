"use client";

// Đăng ký nhà, bước 1: hồ sơ chủ nhà và địa chỉ nhà cho thuê (F02, ảnh duyệt 16/12/2026).
// Tỉnh/Thành và Phường/Xã chọn từ danh mục hiện hành (34 tỉnh, 3.321 phường xã từ 1/7/2025).
import { useEffect, useState } from "react";

import { FieldError, FieldLabel } from "@/components/FieldLabel";
import { FormField } from "@/components/FormField";
import { Icon } from "@/components/ui/icons";
import { ApiError } from "@/lib/api";
import { focusFirstError, needed, type Errors } from "@/lib/validate";

import {
  getProfile,
  listProvinces,
  listWards,
  registerHouse,
  updateProfile,
  type AdminUnit,
  type Household,
  type Profile,
} from "../api";
import styles from "../styles/Register.module.css";
import { WardPicker } from "./WardPicker";

const GENDERS: { value: NonNullable<Profile["gender"]>; label: string }[] = [
  { value: "male", label: "Nam" },
  { value: "female", label: "Nữ" },
  { value: "other", label: "Khác" },
];

/** dd/mm/yyyy → yyyy-mm-dd; null nếu ngày không có thật (vd 31/02). */
function parseDate(text: string): string | null {
  const m = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(text.trim());
  if (!m) return null;
  const [d, mo, y] = [Number(m[1]), Number(m[2]), Number(m[3])];
  const date = new Date(Date.UTC(y, mo - 1, d));
  if (date.getUTCFullYear() !== y || date.getUTCMonth() !== mo - 1 || date.getUTCDate() !== d) return null;
  return `${y}-${String(mo).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
}
const without = (e: Errors, key: string): Errors => {
  const next = { ...e };
  delete next[key];
  return next;
};
const showDate = (iso: string | null) => (iso ? iso.split("-").reverse().join("/") : "");

type Props = { household: Household; onDone: () => Promise<void> };

export function StepOwnerProfile({ household, onDone }: Props) {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [provinces, setProvinces] = useState<AdminUnit[]>([]);
  const [wards, setWards] = useState<AdminUnit[]>([]);
  const [form, setForm] = useState({
    name: "",
    birth: "",
    gender: null as Profile["gender"],
    phone: "",
    line: household.address_line ?? "",
    province: household.province_code ?? "",
    ward: household.ward_code ?? "",
  });
  const [errors, setErrors] = useState<Errors>({});
  const [error, setError] = useState("");
  const [warnings, setWarnings] = useState<string[]>([]);
  const [pending, setPending] = useState(false);

  useEffect(() => {
    Promise.all([getProfile(), listProvinces()])
      .then(([p, list]) => {
        setProfile(p);
        setProvinces(list);
        if (household.province_code) loadWards(household.province_code);
        setForm((f) => ({
          ...f,
          name: p.display_name,
          birth: showDate(p.birth_date),
          gender: p.gender,
          phone: p.phone ?? "",
        }));
      })
      .catch((e) => setError(e instanceof ApiError ? e.message : "Không tải được dữ liệu, vui lòng thử lại"));
    // eslint-disable-next-line react-hooks/exhaustive-deps -- chỉ tải một lần lúc mở bước
  }, []);

  function loadWards(code: string) {
    if (!code) return setWards([]);
    listWards(code)
      .then(setWards)
      .catch(() => setWards([]));
  }

  const errorKey: Partial<Record<keyof typeof form, string>> = {
    name: "name",
    birth: "birth",
    phone: "phone",
    line: "line",
    province: "province",
    ward: "ward",
  };
  const set = (key: keyof typeof form, value: string | Profile["gender"]) => {
    setForm((f) => ({ ...f, [key]: value }));
    const ek = errorKey[key];
    if (ek && errors[ek]) setErrors((e) => without(e, ek)); // sửa ô nào thì tắt lỗi ô đó
  };

  function validate(): Errors {
    const e: Errors = {};
    if (!form.name.trim()) e.name = needed("Họ và tên");
    else if (!/\p{L}/u.test(form.name)) e.name = "Họ tên chưa hợp lệ";
    if (form.birth.trim() && !parseDate(form.birth)) e.birth = "Ngày sinh chưa đúng, nhập dạng 25/03/1980";
    if (!form.phone.trim()) e.phone = needed("Số điện thoại");
    else if (!/^0\d{9,10}$/.test(form.phone.replace(/\D/g, "").replace(/^84(?=\d{9}$)/, "0")))
      e.phone = "Số điện thoại chưa đúng";
    if (!form.line.trim()) e.line = needed("Số nhà, tên đường");
    if (!form.province) e.province = "Vui lòng chọn tỉnh/thành";
    if (!form.ward) e.ward = "Vui lòng chọn phường/xã";
    return e;
  }

  async function onSubmit(ev: React.FormEvent) {
    ev.preventDefault();
    const found = validate();
    setErrors(found);
    if (Object.keys(found).length) return focusFirstError();
    setPending(true);
    setError("");
    try {
      await updateProfile({
        display_name: form.name,
        birth_date: form.birth.trim() ? parseDate(form.birth) : null,
        gender: form.gender,
        phone: form.phone,
      });
      const res = await registerHouse({ address_line: form.line, province_code: form.province, ward_code: form.ward });
      setWarnings(res.warnings);
      await onDone();
    } catch (e) {
      if (e instanceof ApiError && e.status === 409 && e.message.includes("tài khoản khác")) {
        setErrors({ phone: e.message });
        focusFirstError();
      } else setError(e instanceof ApiError ? e.message : "Chưa lưu được, vui lòng thử lại");
    } finally {
      setPending(false);
    }
  }

  if (!profile && !error) return <p className="text-muted">Đang tải...</p>;

  return (
    <form onSubmit={onSubmit} noValidate className="stack">
      <div>
        <h2 className={styles.title}>Ai là chủ nhà?</h2>
        <p className="mt-1.5 text-muted">
          Người đăng ký là chủ nhà. Người thuê và người nhà sẽ được chủ nhà mời vào sau.
        </p>
      </div>
      <div className={styles.panel}>
        <p className="form-legend">
          Ô có dấu <span className="req">*</span> là bắt buộc.
        </p>
        <FormField
          label="Họ và tên"
          name="name"
          icon="user"
          autoComplete="name"
          required
          value={form.name}
          onChange={(e) => set("name", e.target.value)}
          error={errors.name}
          maxLength={100}
        />
        <FormField
          label="Ngày sinh"
          name="birth"
          icon="calendar"
          optional
          inputMode="numeric"
          placeholder="dd/mm/yyyy"
          value={form.birth}
          onChange={(e) => set("birth", e.target.value)}
          error={errors.birth}
        />
        <div className="field" role="group" aria-labelledby="gender-label">
          <span id="gender-label" className="field-label">
            <FieldLabel optional>Giới tính</FieldLabel>
          </span>
          <div className={styles.seg}>
            {GENDERS.map((g) => (
              <button
                key={g.value}
                type="button"
                className={styles.segBtn}
                aria-pressed={form.gender === g.value}
                onClick={() => set("gender", form.gender === g.value ? null : g.value)}
              >
                {g.label}
              </button>
            ))}
          </div>
        </div>
        <FormField
          label="Số điện thoại"
          name="phone"
          icon="phone"
          type="tel"
          autoComplete="tel"
          required
          value={form.phone}
          onChange={(e) => set("phone", e.target.value)}
          error={errors.phone}
        />
        <FormField
          label="Địa chỉ nhà cho thuê"
          name="line"
          icon="house"
          required
          placeholder="Số nhà, tên đường"
          maxLength={200}
          value={form.line}
          onChange={(e) => set("line", e.target.value)}
          error={errors.line}
        />
        <div className={styles.pair}>
          <div className="field">
            <label htmlFor="province" className="field-label">
              <FieldLabel required>Tỉnh/Thành</FieldLabel>
            </label>
            <select
              id="province"
              className={styles.select}
              value={form.province}
              aria-invalid={errors.province ? true : undefined}
              aria-describedby={errors.province ? "province-loi" : undefined}
              onChange={(e) => {
                setForm((f) => ({ ...f, province: e.target.value, ward: "" }));
                setErrors((er) => without(er, "province"));
                loadWards(e.target.value);
              }}
            >
              <option value="">Chọn tỉnh</option>
              {provinces.map((p) => (
                <option key={p.code} value={p.code}>
                  {p.name}
                </option>
              ))}
            </select>
            <FieldError id="province-loi">{errors.province}</FieldError>
          </div>
          <WardPicker
            wards={wards}
            value={form.ward}
            disabled={!form.province}
            error={errors.ward}
            onChange={(code) => set("ward", code)}
          />
        </div>
        <p className={styles.note}>
          <Icon name="lock" />
          Chỉ chủ nhà thấy ngày sinh và giới tính.
        </p>
      </div>
      {warnings.map((w) => (
        <p key={w} className={styles.warn}>
          {w}
        </p>
      ))}
      {error ? (
        <p role="alert" className="alert-error">
          {error}
        </p>
      ) : null}
      <button type="submit" className={`btn btn-primary ${styles.cta}`} disabled={pending}>
        {pending ? "Đang lưu..." : "Tiếp tục"}
      </button>
    </form>
  );
}
