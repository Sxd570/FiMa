import { useEffect, useRef, useState } from "react";
import ui from "../../components/ui.module.css";
import styles from "./Goal.module.css";
import { monthLabel, monthName, monthsBetween, todayISO } from "../../utils/format";
import { savePerMonth } from "../../utils/goal";

const MONTHS = Array.from({ length: 12 }, (_, i) => String(i + 1).padStart(2, "0"));
const YEARS_AHEAD = 15;

const plural = (months) => `${months} ${months === 1 ? "month" : "months"}`;

/** What to say under the month, and in which tone. An `invalid` month can't be saved. */
function describe({ value, initial, target, saved, today }) {
  if (!value) return { text: "Pick a month to see how much to save each month." };

  const months = monthsBetween(today, value);
  const left = target - saved;
  if (months < 1) {
    // A goal that is already due can still be edited without choosing a new month.
    if (value !== initial) return { text: `Pick a month after ${monthLabel(today)}.`, tone: "danger", invalid: true };
    if (target > 0 && left <= 0) return { text: "You’ve already saved enough for this goal." };
    if (months === 0) return { text: "This is due this month." };
    return { text: `This was due in ${monthLabel(value)}. Pick a new month to see how much to save.`, tone: "warn" };
  }
  if (!(target > 0)) return { text: `${plural(months)} to save. Add a target amount to see how much each month.` };
  if (left <= 0) return { text: "You’ve already saved enough for this goal." };
  return { text: `Save about ${savePerMonth(left, months)} a month for ${plural(months)}.`, tone: "accent" };
}

/**
 * Month and year selects, sent with the form as `targetMonth` ("YYYY-MM", or "" for none).
 * The API can't clear a target month, so a goal that has one (`initial`) can only change it.
 */
export default function TargetMonth({ initial = "", target, saved = 0 }) {
  const today = todayISO();
  const [month, setMonth] = useState(initial.slice(5, 7));
  const [year, setYear] = useState(initial.slice(0, 4));
  const monthRef = useRef(null);

  const thisYear = Number(today.slice(0, 4));
  const firstYear = initial ? Math.min(Number(initial.slice(0, 4)), thisYear) : thisYear;
  const lastYear = Math.max(Number(initial.slice(0, 4)), thisYear + YEARS_AHEAD);
  const years = Array.from({ length: lastYear - firstYear + 1 }, (_, i) => String(firstYear + i));

  const value = month && year ? `${year}-${month}` : "";
  const { text, tone, invalid } = describe({ value, initial, target: Number(target), saved: Number(saved), today });

  useEffect(() => {
    monthRef.current.setCustomValidity(invalid ? text : "");
  }, [invalid, text]);

  return (
    <div role="group" aria-label="Target month" className={ui.field}>
      <span className={ui.label}>
        Target month {!initial && <span className={ui.optional}>(optional)</span>}
      </span>
      <div className={styles.targetMonth}>
        <select
          ref={monthRef}
          aria-label="Month"
          className={ui.input}
          required={Boolean(year)}
          value={month}
          onChange={(e) => setMonth(e.target.value)}
        >
          {!initial && <option value="">Month</option>}
          {MONTHS.map((m) => (
            <option key={m} value={m}>
              {monthName(`2000-${m}`)}
            </option>
          ))}
        </select>
        <select
          aria-label="Year"
          className={ui.input}
          required={Boolean(month)}
          value={year}
          onChange={(e) => setYear(e.target.value)}
        >
          {!initial && <option value="">Year</option>}
          {years.map((y) => (
            <option key={y} value={y}>
              {y}
            </option>
          ))}
        </select>
      </div>
      <input type="hidden" name="targetMonth" value={value} />
      <span role="status" data-tone={tone} className={`${ui.hint} ${styles.targetHint}`}>
        {text}
      </span>
    </div>
  );
}
