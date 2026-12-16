"use client";

// Chạy một thao tác lưu: báo lỗi tiếng Việt, báo "Đã lưu", chống bấm hai lần.
import { useState } from "react";

import { ApiError } from "@/lib/api";

export function useSave() {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState("");

  async function run(action: () => Promise<unknown>, message = "Đã lưu"): Promise<boolean> {
    setPending(true);
    setError("");
    setDone("");
    try {
      await action();
      setDone(message);
      return true;
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Không lưu được, vui lòng thử lại");
      return false;
    } finally {
      setPending(false);
    }
  }
  return { pending, error, done, run };
}
