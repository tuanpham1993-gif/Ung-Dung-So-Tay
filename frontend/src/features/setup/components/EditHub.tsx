"use client";

// Màn sửa sau thiết lập: khoản phí, đồng hồ, loại xe (FR-SET-03, 04, 05, 06, 08).
import { useCallback, useEffect, useState } from "react";

import { ApiError } from "@/lib/api";

import { getStructure, type Room } from "../api";
import styles from "../styles/Edit.module.css";
import { FeesEditor } from "./FeesEditor";
import { MetersEditor } from "./MetersEditor";
import { VehiclesEditor } from "./VehiclesEditor";

const TABS = [
  { key: "fees", label: "Khoản phí" },
  { key: "meters", label: "Đồng hồ" },
  { key: "vehicles", label: "Loại xe" },
] as const;
type Tab = (typeof TABS)[number]["key"];

export function EditHub() {
  const [tab, setTab] = useState<Tab>("fees");
  const [rooms, setRooms] = useState<Room[] | null>(null);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      setRooms((await getStructure()).rooms);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không tải được dữ liệu");
    }
  }, []);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  return (
    <div className="stack">
      <h1 className="page-title">Sửa phí, đồng hồ, loại xe</h1>
      <div className={styles.hub}>
        <div className={styles.tabs} role="tablist" aria-orientation="vertical">
          {TABS.map((t) => (
            <button
              key={t.key}
              type="button"
              role="tab"
              aria-selected={tab === t.key}
              className={`${styles.tab} ${tab === t.key ? styles.tabOn : ""}`}
              onClick={() => setTab(t.key)}
            >
              {t.label}
            </button>
          ))}
        </div>
        <div className={styles.hubBody}>
          {error && (
            <p role="alert" className="alert-error">
              {error}
            </p>
          )}
          {rooms === null && !error && <p className="text-muted">Đang tải...</p>}
          {rooms && tab === "fees" && <FeesEditor rooms={rooms} />}
          {rooms && tab === "meters" && <MetersEditor rooms={rooms} />}
          {rooms && tab === "vehicles" && <VehiclesEditor />}
        </div>
      </div>
    </div>
  );
}
