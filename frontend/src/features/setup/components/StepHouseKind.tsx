"use client";

// Đăng ký nhà, bước 2: chọn kiểu nhà (F02, ảnh duyệt 16/12/2026).
// Đang làm: Nhà nhiều lầu, Dãy nhà trọ. Nhà nguyên căn, Chung cư mini: sắp có, bấm vào ra trang 404 (theo anh Tuấn).
import Link from "next/link";
import { useState } from "react";

import { Icon } from "@/components/ui/icons";
import { ApiError } from "@/lib/api";

import { registerHouse, type HouseKind, type Household } from "../api";
import styles from "../styles/Register.module.css";

// Hình minh họa: nét theo màu thương hiệu, cửa màu nhấn. Màu lấy từ biến CSS (tokens.css).
const ink = "var(--brand-dark)";
const soft = "var(--brand-soft)";
const accent = "var(--accent)";

function PicFloors() {
  const wins = [28, 42, 56].flatMap((y) => [27, 40, 53].map((x) => [x, y]));
  return (
    <svg width="90" height="84" viewBox="0 0 90 84" aria-hidden="true">
      <path
        d="M15 22 45 6l30 16"
        fill="none"
        stroke={ink}
        strokeWidth="4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <rect x="20" y="22" width="50" height="58" rx="3" fill="var(--surface)" stroke={ink} strokeWidth="3" />
      {wins.map(([x, y]) => (
        <rect key={`${x}-${y}`} x={x} y={y} width="11" height="9" rx="2" fill={soft} stroke={ink} strokeWidth="2" />
      ))}
      <rect x="39" y="68" width="12" height="12" rx="2" fill={accent} />
    </svg>
  );
}
function PicRow() {
  return (
    <svg width="120" height="70" viewBox="0 0 120 70" aria-hidden="true">
      <path d="M4 26h112" stroke={ink} strokeWidth="4" strokeLinecap="round" />
      {[0, 1, 2, 3, 4].map((i) => (
        <g key={i}>
          <rect x={6 + i * 22} y="28" width="20" height="36" fill="var(--surface)" stroke={ink} strokeWidth="2.5" />
          <rect
            x={12 + i * 22}
            y="44"
            width="8"
            height="20"
            rx="1"
            fill={i === 2 ? accent : soft}
            stroke={ink}
            strokeWidth="1.8"
          />
        </g>
      ))}
      <path d="M2 66h116" stroke="var(--line)" strokeWidth="3" />
    </svg>
  );
}
function PicWhole() {
  return (
    <svg width="90" height="80" viewBox="0 0 90 80" aria-hidden="true">
      <path
        d="M12 36 45 10l33 26"
        fill="none"
        stroke={ink}
        strokeWidth="4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <rect x="20" y="34" width="50" height="42" rx="3" fill="var(--surface)" stroke={ink} strokeWidth="3" />
      <rect x="27" y="44" width="13" height="11" rx="2" fill={soft} stroke={ink} strokeWidth="2" />
      <rect x="50" y="52" width="13" height="24" rx="2" fill={accent} />
      <rect x="58" y="14" width="8" height="14" fill={ink} />
    </svg>
  );
}
function PicMini() {
  const wins = [13, 24, 35, 46, 57].flatMap((y) => [21, 35, 49].map((x) => [x, y]));
  return (
    <svg width="80" height="86" viewBox="0 0 80 86" aria-hidden="true">
      <rect x="14" y="6" width="52" height="76" rx="4" fill="var(--surface)" stroke={ink} strokeWidth="3" />
      {wins.map(([x, y]) => (
        <rect key={`${x}-${y}`} x={x} y={y} width="9" height="7" rx="1.5" fill={soft} stroke={ink} strokeWidth="1.8" />
      ))}
      <rect x="33" y="68" width="14" height="14" rx="2" fill={accent} />
    </svg>
  );
}

const KINDS: { kind: HouseKind; name: string; desc: string; pic: () => React.ReactElement; soonHref?: string }[] = [
  { kind: "multi_floor", name: "Nhà nhiều lầu", desc: "Phòng chia theo lầu, có thể có tầng trệt", pic: PicFloors },
  { kind: "row_house", name: "Dãy nhà trọ", desc: "Một hoặc nhiều dãy phòng nối nhau, cửa ra sân", pic: PicRow },
  {
    kind: "whole_house",
    name: "Nhà nguyên căn",
    desc: "Cho thuê cả căn cho một hộ",
    pic: PicWhole,
    soonHref: "/chu-nha/thiet-lap/nha-nguyen-can",
  },
  {
    kind: "mini_apartment",
    name: "Chung cư mini",
    desc: "Nhiều tầng, phòng đánh mã như 101, 202",
    pic: PicMini,
    soonHref: "/chu-nha/thiet-lap/chung-cu-mini",
  },
];

type Props = { household: Household; locked: boolean; onDone: () => Promise<void> };

export function StepHouseKind({ household, locked, onDone }: Props) {
  const [kind, setKind] = useState<HouseKind | null>(household.house_kind ?? null);
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function next() {
    if (!kind || !household.address_line || !household.province_code || !household.ward_code) return;
    setPending(true);
    setError("");
    try {
      await registerHouse({
        house_kind: kind,
        address_line: household.address_line,
        province_code: household.province_code,
        ward_code: household.ward_code,
      });
      await onDone();
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Chưa lưu được, vui lòng thử lại");
    } finally {
      setPending(false);
    }
  }

  return (
    <section className="stack">
      <div>
        <h2 className={styles.title}>Nhà anh/chị thuộc kiểu nào?</h2>
        <p className="mt-1.5 text-muted">
          Chọn kiểu gần nhất. Bước sau app dựng sẵn lầu, dãy và phòng theo kiểu này, sửa lại được.
        </p>
      </div>
      <div className={styles.types}>
        {KINDS.map((k) => {
          const body = (
            <>
              {k.soonHref ? <span className={styles.soon}>Sắp có</span> : null}
              {kind === k.kind && !k.soonHref ? (
                <span className={styles.tick}>
                  <Icon name="check" className="h-4 w-4" />
                </span>
              ) : null}
              <span className={styles.typePic}>
                <k.pic />
              </span>
              <span className={styles.typeName}>{k.name}</span>
              <span className={styles.typeDesc}>{k.desc}</span>
            </>
          );
          return k.soonHref ? (
            <Link key={k.kind} href={k.soonHref} className={styles.type}>
              {body}
            </Link>
          ) : (
            <button
              key={k.kind}
              type="button"
              className={styles.type}
              aria-pressed={kind === k.kind}
              disabled={locked && household.house_kind !== k.kind}
              onClick={() => setKind(k.kind)}
            >
              {body}
            </button>
          );
        })}
      </div>
      {locked ? (
        <p className={styles.note}>
          <Icon name="alert-circle" />
          Nhà đã có phòng nên không đổi kiểu ở đây được. Muốn đổi, sửa lầu, dãy trong Thiết lập nhà.
        </p>
      ) : (
        <p className={styles.note}>
          <Icon name="alert-circle" />
          Có cả nhà lầu lẫn dãy trọ? Chọn một kiểu trước, thêm khu khác sau trong Thiết lập nhà.
        </p>
      )}
      {error ? (
        <p role="alert" className="alert-error">
          {error}
        </p>
      ) : null}
      <button type="button" className={`btn btn-primary ${styles.cta}`} disabled={!kind || pending} onClick={next}>
        {pending ? "Đang lưu..." : "Tiếp tục"}
      </button>
    </section>
  );
}
