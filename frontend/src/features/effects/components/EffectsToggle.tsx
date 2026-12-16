"use client";

// Nút bật/tắt hiệu ứng (F13): nút biểu tượng 44px, nhớ lựa chọn trên máy.
import { Icon } from "@/components/ui/icons";

import { setEffectsEnabled, useEffectsEnabled } from "../lib/preference";

export function EffectsToggle() {
  const enabled = useEffectsEnabled();
  if (enabled === null) return <span className="icon-btn" aria-hidden="true" />;
  return (
    <button
      type="button"
      className="icon-btn"
      aria-pressed={enabled}
      aria-label={enabled ? "Tắt hiệu ứng" : "Bật hiệu ứng"}
      title={enabled ? "Tắt hiệu ứng" : "Bật hiệu ứng"}
      onClick={() => setEffectsEnabled(!enabled)}
    >
      <Icon name="sparkles" />
    </button>
  );
}
