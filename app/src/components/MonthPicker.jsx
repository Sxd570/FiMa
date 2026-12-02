import { CalendarDays, ChevronLeft, ChevronRight } from "lucide-react";
import ui from "./ui.module.css";
import { monthLabel, shiftMonth } from "../utils/format";

/** ‹ November 2026 › — steps the shared month back and forward. */
export default function MonthPicker({ month, onChange }) {
  const label = monthLabel(month);
  return (
    <div className={ui.monthPicker} role="group" aria-label="Month">
      <button
        type="button"
        className={ui.iconButton}
        aria-label={`Previous month (${monthLabel(shiftMonth(month, -1))})`}
        onClick={() => onChange(shiftMonth(month, -1))}
      >
        <ChevronLeft size={18} aria-hidden="true" />
      </button>
      <span className={ui.monthLabel} aria-live="polite">
        <CalendarDays size={16} aria-hidden="true" />
        {label}
      </span>
      <button
        type="button"
        className={ui.iconButton}
        aria-label={`Next month (${monthLabel(shiftMonth(month, 1))})`}
        onClick={() => onChange(shiftMonth(month, 1))}
      >
        <ChevronRight size={18} aria-hidden="true" />
      </button>
    </div>
  );
}
