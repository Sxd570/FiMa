import Icon from "./Icon";
import ui from "./ui.module.css";
import { monthLabel, shiftMonth } from "../utils/format";

/** Previous / next stepper. `month` is "YYYY-MM"; with `byYear` it shows and moves the year. */
export default function MonthPicker({ month, onChange, byYear = false }) {
  const unit = byYear ? "year" : "month";
  const step = byYear ? 12 : 1;

  return (
    <div className={ui.monthPicker}>
      <button type="button" aria-label={`Previous ${unit}`} onClick={() => onChange(shiftMonth(month, -step))}>
        <Icon name="previous" />
      </button>
      <span aria-live="polite">{byYear ? month.slice(0, 4) : monthLabel(month)}</span>
      <button type="button" aria-label={`Next ${unit}`} onClick={() => onChange(shiftMonth(month, step))}>
        <Icon name="next" />
      </button>
    </div>
  );
}
