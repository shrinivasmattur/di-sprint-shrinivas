import { CheckCircle2, XCircle } from "lucide-react";
import type { OrderStatus } from "../types";

export function StatusBadge({ status }: { status: OrderStatus }) {
  if (status === "ACCEPTED") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-brand-mint px-2.5 py-1 text-xs font-semibold text-brand-deep">
        <CheckCircle2 className="h-3.5 w-3.5 text-brand-emerald" />
        Accepted
      </span>
    );
  }

  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-rose-100 px-2.5 py-1 text-xs font-semibold text-rose-800">
      <XCircle className="h-3.5 w-3.5 text-rose-600" />
      Rejected (Late)
    </span>
  );
}
