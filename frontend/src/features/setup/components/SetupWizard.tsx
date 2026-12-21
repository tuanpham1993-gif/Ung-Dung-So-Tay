"use client";

// Trình thiết lập nhà (FR-SET-01). Mỗi bước lưu ngay lên máy chủ nên thoát giữa chừng rồi quay lại vẫn còn.
// Ba bước đầu là "đăng ký nhà" theo ảnh anh Tuấn duyệt 16/12/2026: chủ nhà, kiểu nhà, dựng nhà; sau đó là thu tiền.
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { ApiError } from "@/lib/api";

import {
  getHousehold,
  getPresets,
  getStructure,
  listFees,
  listMeters,
  listVehicleTypes,
  type FeeTemplate,
  type Household,
  type Meter,
  type Presets,
  type Structure,
  type VehicleType,
} from "../api";
import reg from "../styles/Register.module.css";
import styles from "../styles/Setup.module.css";
import { StepCycle } from "./StepCycle";
import { StepFees } from "./StepFees";
import { StepBuild } from "./StepBuild";
import { StepHouseKind } from "./StepHouseKind";
import { StepMeters } from "./StepMeters";
import { StepOwnerProfile } from "./StepOwnerProfile";
import { StepStructure } from "./StepStructure";

type Data = {
  household: Household;
  structure: Structure;
  fees: FeeTemplate[];
  vehicles: VehicleType[];
  meters: Meter[];
  presets: Presets;
};

const STEP_NAMES = ["Chủ nhà", "Kiểu nhà", "Dựng nhà", "Bảng phí", "Đồng hồ", "Chu kỳ"];

/** Bước còn dở đầu tiên: nhà đã có phòng (vd nạp từ file) thì vào thẳng phần dựng nhà để xem, sửa. */
function firstOpenStep(d: Data): number {
  if (d.structure.rooms.length > 0) return 2;
  if (d.household.house_kind) return 2;
  if (d.household.address_line) return 1;
  return 0;
}

/** Kiểu nhà cũ (preset của màn sửa cấu trúc) đoán từ dữ liệu đang có. */
function presetKey(d: Data): string {
  const s = d.structure;
  if (s.buildings.length > 0) return s.floors.length > 0 ? "multi_building_floors" : "multi_building";
  if (s.floors.length > 0 || d.household.house_kind === "multi_floor") return "multi_floor";
  return "single_row";
}

async function load(): Promise<Data> {
  const [household, structure, fees, vehicles, meters, presets] = await Promise.all([
    getHousehold(),
    getStructure(),
    listFees(),
    listVehicleTypes(),
    listMeters(),
    getPresets(),
  ]);
  return { household, structure, fees, vehicles, meters, presets };
}

export function SetupWizard() {
  const router = useRouter();
  const [data, setData] = useState<Data | null>(null);
  const [error, setError] = useState("");
  const [step, setStep] = useState(0);
  const reload = useCallback(async () => setData(await load()), []);
  const advance = useCallback(async () => {
    const d = await load();
    setData(d);
    setStep((s) => Math.max(s + 1, firstOpenStep(d)));
  }, []);

  useEffect(() => {
    load()
      .then((d) => {
        setData(d);
        setStep(firstOpenStep(d));
      })
      .catch((e) => setError(e instanceof ApiError ? e.message : "Không tải được dữ liệu, vui lòng thử lại"));
  }, []);

  if (error)
    return (
      <p role="alert" className="alert-error">
        {error}
      </p>
    );
  if (!data) return <p className="text-muted">Đang tải...</p>;

  const houseType = data.presets.house_types.find((t) => t.key === presetKey(data)) ?? null;
  const hasRooms = data.structure.rooms.length > 0;
  const back = () => setStep((s) => Math.max(0, s - 1));
  const next = () => setStep((s) => Math.min(STEP_NAMES.length - 1, s + 1));

  return (
    <div className="stack">
      <h1 className="page-title">Thiết lập nhà</h1>
      {data.household.setup_completed && (
        <p className={styles.ok}>
          Nhà đã thiết lập xong. Bạn có thể xem lại và sửa ở đây.{" "}
          <Link href="/chu-nha" className="brand-label">
            Về trang chủ
          </Link>
        </p>
      )}
      <div className={styles.wizard}>
        <nav aria-label="Các bước thiết lập" className={styles.sideSteps}>
          <ol className={styles.sideList}>
            {STEP_NAMES.map((name, i) => {
              // Chưa thiết lập xong: chỉ quay lại bước đã qua. Đã xong: xem và sửa bước nào cũng được.
              const reachable = data.household.setup_completed || i <= step;
              return (
                <li key={name}>
                  <button
                    type="button"
                    disabled={!reachable}
                    aria-current={i === step ? "step" : undefined}
                    className={`${styles.sideItem} ${i === step ? styles.sideOn : ""}`}
                    onClick={() => setStep(i)}
                  >
                    <span className={`${styles.sideMark} ${i < step ? styles.sideDone : ""}`} aria-hidden="true">
                      {i < step ? "✓" : i + 1}
                    </span>
                    {name}
                  </button>
                </li>
              );
            })}
          </ol>
        </nav>
        <div className={styles.content}>
          <nav
            aria-label="Các bước thiết lập (điện thoại)"
            className={`stack ${styles.topSteps}`}
            style={{ gap: "0.5rem" }}
          >
            <div className={reg.progress}>
              {STEP_NAMES.map((name, i) => (
                <span key={name} className={i <= step ? reg.on : ""} />
              ))}
            </div>
            <div className="flex items-center justify-between gap-2">
              <p className={reg.stepLabel} aria-current="step">
                Bước {step + 1}/{STEP_NAMES.length} · {STEP_NAMES[step]}
              </p>
              {step > 0 ? (
                <button type="button" className="brand-label min-h-11" onClick={() => setStep(step - 1)}>
                  Quay lại bước {step}
                </button>
              ) : null}
            </div>
          </nav>
          {step === 0 && <StepOwnerProfile household={data.household} onDone={advance} />}
          {step === 1 && <StepHouseKind household={data.household} locked={hasRooms} onDone={advance} />}
          {step === 2 && hasRooms && houseType && (
            <StepStructure
              houseType={houseType}
              structure={data.structure}
              onSaved={reload}
              onBack={back}
              onNext={next}
            />
          )}
          {step === 2 && !hasRooms && data.household.house_kind && (
            <StepBuild kind={data.household.house_kind} onDone={advance} />
          )}
          {step === 3 && (
            <StepFees
              presets={data.presets.fees}
              vehiclePresets={data.presets.vehicle_types}
              fees={data.fees}
              vehicles={data.vehicles}
              rooms={data.structure.rooms}
              onSaved={reload}
              onBack={back}
              onNext={next}
            />
          )}
          {step === 4 && (
            <StepMeters
              household={data.household}
              rooms={data.structure.rooms}
              fees={data.fees}
              meters={data.meters}
              onSaved={reload}
              onBack={back}
              onNext={next}
            />
          )}
          {step === 5 && (
            <StepCycle
              household={data.household}
              rooms={data.structure.rooms}
              vehicles={data.vehicles}
              onBack={back}
              onDone={() => router.replace("/chu-nha")}
            />
          )}
        </div>
      </div>
    </div>
  );
}
