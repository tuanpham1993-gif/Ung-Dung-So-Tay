"use client";
// Hộp xác nhận bắt buộc nhập lý do – mọi thao tác quản trị đều phải có lý do (BR-23).
import { useState, type ReactNode } from "react";

import { Button, Field, inputClass } from "./ui";

export function ReasonDialog({
  title, confirmLabel, danger, children, onConfirm, onClose,
}: {
  title: string; confirmLabel: string; danger?: boolean; children?: ReactNode;
  onConfirm: (reason: string) => void; onClose: () => void;
}) {
  const [reason, setReason] = useState("");
  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-black/40 p-4 sm:items-center" role="dialog" aria-modal>
      <div className="w-full max-w-md rounded-xl bg-white p-5 shadow-xl">
        <h3 className="text-lg font-bold">{title}</h3>
        <div className="mt-3 flex flex-col gap-3">
          {children}
          <Field label="Lý do (bắt buộc)">
            <textarea className={`${inputClass} py-2`} rows={3} value={reason} onChange={(e) => setReason(e.target.value)} />
          </Field>
        </div>
        <div className="mt-4 flex justify-end gap-2">
          <Button variant="secondary" onClick={onClose}>Hủy</Button>
          <Button variant={danger ? "danger" : "primary"} disabled={reason.trim().length < 5} onClick={() => onConfirm(reason.trim())}>
            {confirmLabel}
          </Button>
        </div>
        <p className="mt-2 text-sm text-gray-500">Thao tác được ghi vào nhật ký quản trị.</p>
      </div>
    </div>
  );
}
