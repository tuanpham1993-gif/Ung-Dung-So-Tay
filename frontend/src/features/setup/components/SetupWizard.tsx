"use client";

// Trình thiết lập nhà 5 bước (FR-SET-01). Mỗi bước lưu ngay lên máy chủ nên thoát giữa chừng rồi quay lại vẫn còn.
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
import styles from "../styles/Setup.module.css";
import { StepCycle } from "./StepCycle";
import { StepFees } from "./StepFees";
import { StepHouseType } from "./StepHouseType";
import { StepMeters } from "./StepMeters";
import { StepStructure } from "./StepStructure";

type Data = {
  household: Household;
  structure: Structure;
  fees: FeeTemplate[];
  vehicles: VehicleType[];
  meters: Meter[];
  presets: Presets;
};

const STEP_NAMES = ["Kiểu nhà", "Cấu trúc", "Bảng phí", "Đồng hồ", "Chu kỳ"];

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
  const [houseTypeKey, setHouseTypeKey] = useState<string | null>(null);

  const reload = useCallback(async () => setData(await load()), []);

  useEffect(() => {
    load()
      .then((d) => {
        setData(d);
        // Đã có phòng thì nhảy qua bước chọn kiểu nhà, đoán kiểu từ dữ liệu hiện có.
        if (d.structure.rooms.length > 0) {
          const key =
            d.structure.buildings.length > 0
              ? d.structure.floors.length > 0
                ? "multi_building_floors"
                : "multi_building"
              : d.structure.floors.length > 0
                ? "multi_floor"
                : "single_row";
          setHouseTypeKey(key);
          setStep(1);
        }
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

  const houseType = data.presets.house_types.find((t) => t.key === houseTypeKey) ?? null;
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
      <ol className={styles.steps} aria-label="Các bước thiết lập">
        {STEP_NAMES.map((name, i) => (
          <li
            key={name}
            aria-current={i === step ? "step" : undefined}
            className={`${styles.step} ${i === step ? styles.stepActive : ""} ${i < step ? styles.stepDone : ""}`}
          >
            {i + 1}. {name}
          </li>
        ))}
      </ol>
      {step === 0 && (
        <StepHouseType
          types={data.presets.house_types}
          selected={houseTypeKey}
          onSelect={setHouseTypeKey}
          onNext={next}
        />
      )}
      {step === 1 && houseType && (
        <StepStructure houseType={houseType} structure={data.structure} onSaved={reload} onBack={back} onNext={next} />
      )}
      {step === 2 && (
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
      {step === 3 && (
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
      {step === 4 && (
        <StepCycle
          household={data.household}
          rooms={data.structure.rooms}
          vehicles={data.vehicles}
          onBack={back}
          onDone={() => router.replace("/chu-nha")}
        />
      )}
    </div>
  );
}
