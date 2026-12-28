import Icon from "./Icon";
import ui from "./ui.module.css";
import { monthLabel, shiftMonth } from "../utils/format";

/** Previous / next month stepper. `month` is "YYYY-MM". */
export default function MonthPicker({ month, onChange }) {
  return (
    <div className={ui.monthPicker}>
      <button type="button" aria-label="Previous month" onClick={() => onChange(shiftMonth(month, -1))}>
        <Icon name="previous" />
      </button>
      <span aria-live="polite">{monthLabel(month)}</span>
      <button type="button" aria-label="Next month" onClick={() => onChange(shiftMonth(month, 1))}>
        <Icon name="next" />
      </button>
    </div>
  );
}
