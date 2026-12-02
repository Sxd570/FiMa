import { CircleAlert, Check, TriangleAlert } from "lucide-react";
import ui from "./ui.module.css";

/** Horizontal bar. `pct` is clamped to 0–100; `label` is read out by screen readers. */
export function ProgressBar({ pct, color = "var(--primary)", label, large = false }) {
  const width = Math.max(0, Math.min(100, Math.round(pct || 0)));
  return (
    <div role="img" aria-label={label} className={large ? ui.trackLarge : ui.track}>
      <div className={ui.bar} style={{ width: `${width}%`, background: color }} />
    </div>
  );
}

/**
 * A budget's status, from the API's own flags so it matches the Overview counts
 * and the MCP tools: over = spent at or above the limit, near = at least 90% spent.
 */
export function budgetStatus(budget) {
  if (budget.is_over_limit) return "over";
  if (budget.is_limit_reached) return "near";
  return "ok";
}

export const STATUS_BAR_COLOR = {
  over: "var(--danger-bar)",
  near: "var(--warning-bar)",
  ok: "var(--primary)",
};

export function StatusBadge({ status, okLabel = "On track", overLabel = "Over budget" }) {
  if (status === "over") {
    return (
      <span className={ui.badgeOver}>
        <CircleAlert size={12} strokeWidth={2.5} aria-hidden="true" />
        {overLabel}
      </span>
    );
  }
  if (status === "near") {
    return (
      <span className={ui.badgeNear}>
        <TriangleAlert size={12} strokeWidth={2.5} aria-hidden="true" />
        Near limit
      </span>
    );
  }
  return (
    <span className={ui.badgeOk}>
      <Check size={12} strokeWidth={2.8} aria-hidden="true" />
      {okLabel}
    </span>
  );
}
