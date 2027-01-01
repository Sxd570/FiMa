import { useState } from "react";
import Icon from "../../components/Icon";
import LoadError from "../../components/LoadError";
import Select from "../../components/Select";
import useLoad from "../../hooks/useLoad";
import TransactionLine from "./TransactionLine";
import ui from "../../components/ui.module.css";
import styles from "./Dashboard.module.css";
import { compactMoney, formatMoney, monthLabel, monthName, weekdayName } from "../../utils/format";
import { getTransactions } from "../../services/transaction";
import { budgetLabel } from "./report";

const CHARTS = [
  { value: "overview", label: "Overview" },
  { value: "breakdown", label: "Breakdown" },
];

/** Gridlines from 0 to a round number that fits `max`. */
function getTicks(max) {
  const rough = Math.max(max, 400) / 4;
  const unit = 10 ** Math.floor(Math.log10(rough));
  const step = [1, 2, 2.5, 5, 10].find((n) => n * unit >= rough) * unit;
  return Array.from({ length: Math.ceil(Math.max(max, 400) / step) + 1 }, (_, i) => i * step);
}

/** Names of a day ("27 November") or month ("November 2026"), in this period and the one before. */
function slotNames(index, period) {
  if (period.byYear) {
    const month = String(index + 1).padStart(2, "0");
    return { now: monthLabel(`${period.key}-${month}`), before: monthLabel(`${period.previousKey}-${month}`) };
  }
  return { now: `${index + 1} ${period.name}`, before: `${index + 1} ${period.previousName}` };
}

function Lines({ report, percent, count }) {
  const point = (slot, i) => `${((i + 0.5) / count) * 100},${100 - percent(slot.spent)}`;
  const begun = report.slots.slice(0, report.elapsed);
  const last = begun.length - 1;

  return (
    <>
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true" className={styles.lines}>
        <polyline points={report.previousSlots.map(point).join(" ")} className={styles.linePrevious} />
        <polyline points={begun.map(point).join(" ")} className={styles.lineCurrent} />
      </svg>
      {last >= 0 && (
        <span
          aria-hidden="true"
          className={styles.lastPoint}
          style={{ left: `${((last + 0.5) / count) * 100}%`, top: `${100 - percent(begun[last].spent)}%` }}
        />
      )}
    </>
  );
}

const loadDay = (date, signal) => getTransactions({ from_date: date, to_date: date, page_size: 1000 }, { signal });

function DayTransactions({ date, colorOf }) {
  const { data, error, reload } = useLoad(loadDay, date, "Couldn’t load transactions. Please try again.");
  if (error) return <LoadError message={error} onRetry={reload} />;
  if (!data) return <p className={styles.hint}>Loading transactions…</p>;

  return (
    <ul className={styles.detailsList}>
      {data.transactions.map((t) => (
        <TransactionLine
          key={t.transaction_id}
          transaction={t}
          color={colorOf(budgetLabel(t.budget_name))}
          hideDate
        />
      ))}
    </ul>
  );
}

/** Where the money went on the chosen day, or in the chosen month. */
function Details({ index, period, report, colorOf, onClose }) {
  const { budgets, spent } = report.slots[index];
  const before = report.previousSlots[index];
  const names = slotNames(index, period);
  const date = `${period.key}-${String(index + 1).padStart(2, "0")}`;
  const title = period.byYear ? names.now : `${weekdayName(date)} ${names.now}`;
  const unfinished = period.byYear && report.ongoing && index === report.elapsed - 1;

  return (
    <div className={styles.details}>
      <div className={styles.detailsTop}>
        <div>
          <h3>
            {title}: {spent ? `${formatMoney(spent)} spent` : "nothing spent"}
            {unfinished && " so far"}
          </h3>
          {before && (
            <p>
              {names.before}: {before.spent ? formatMoney(before.spent) : "nothing spent"}
            </p>
          )}
        </div>
        <button type="button" aria-label="Close details" className={ui.dialogClose} onClick={onClose}>
          <Icon name="close" size={16} />
        </button>
      </div>
      {period.byYear ? (
        <ul className={styles.detailsList}>
          {budgets.map(({ name, amount }) => (
            <TransactionLine
              key={name}
              color={colorOf(name)}
              name={name}
              note={`${Math.round((amount / spent) * 100)}% of the month`}
              amount={formatMoney(amount)}
            />
          ))}
        </ul>
      ) : (
        <DayTransactions date={date} colorOf={colorOf} />
      )}
    </div>
  );
}

/**
 * Spending per day of a month, or per month of a year. Overview compares it with the
 * period before; Breakdown splits it by budget. Clicking a day or month shows its details.
 * `legend` is [{ name, color }].
 */
export default function SpendingChart({ period, report, budgets, legend, colorOf }) {
  const [chart, setChart] = useState("overview");
  const [picked, setPicked] = useState(null);
  const { slots, previousSlots, elapsed } = report;
  const { byYear } = period;
  const overview = chart === "overview";

  // The month before can have more days, and Overview draws those too.
  const count = overview ? Math.max(slots.length, previousSlots.length) : slots.length;
  const shown = overview ? [...slots, ...previousSlots] : slots;
  const ticks = getTicks(Math.max(...shown.map((slot) => slot.spent)));
  const percent = (amount) => (amount / ticks[ticks.length - 1]) * 100;
  const columns = Array.from({ length: count }, (_, i) => i);

  const describe = (i) => {
    const names = slotNames(i, period);
    const now = `${names.now}: ${i < elapsed ? formatMoney(slots[i].spent) : "nothing yet"}`;
    return overview && previousSlots[i] ? `${now}, ${names.before}: ${formatMoney(previousSlots[i].spent)}` : now;
  };

  return (
    <section aria-label="Spending" className={`${ui.card} ${styles.chartCard}`}>
      <div className={styles.panelHeader}>
        <h2 className={ui.sectionTitle}>{byYear ? "Spending month by month" : "Spending day by day"}</h2>
        <Select label="Chart" options={CHARTS} value={chart} onChange={setChart} />
      </div>

      <div className={styles.legend}>
        {overview ? (
          <>
            <span className={styles.legendCurrent}>{period.name}</span>
            <span className={styles.legendPrevious}>{period.previousName}</span>
          </>
        ) : (
          legend.map(({ name, color }) => (
            <span key={name}>
              <i className={styles.dot} style={{ background: color }} />
              {name}
            </span>
          ))
        )}
      </div>

      <div className={styles.chart}>
        <div className={styles.plot}>
          {ticks.map((tick) => (
            <div key={tick} className={styles.gridline} style={{ bottom: `${percent(tick)}%` }}>
              <span>{tick ? compactMoney(tick) : "0"}</span>
            </div>
          ))}
          <div className={styles.columns} data-year={byYear}>
            {columns.map((i) => (
              <button
                key={i}
                type="button"
                title={describe(i)}
                aria-label={describe(i)}
                aria-pressed={picked === i}
                disabled={i >= elapsed}
                onClick={() => setPicked(picked === i ? null : i)}
              >
                {!overview && slots[i].spent > 0 && (
                  <span className={styles.stack} style={{ height: `${percent(slots[i].spent)}%` }}>
                    {[...slots[i].budgets]
                      // The same order in every column, with the first budget at the bottom.
                      .sort((a, b) => budgets.indexOf(b.name) - budgets.indexOf(a.name))
                      .map(({ name, amount }) => (
                        <span key={name} style={{ flexGrow: amount, background: colorOf(name) }} />
                      ))}
                  </span>
                )}
              </button>
            ))}
          </div>
          {overview && <Lines report={report} percent={percent} count={count} />}
        </div>
        <div className={styles.axis} aria-hidden="true">
          {columns.map((i) => (
            <span key={i}>
              {byYear && monthName(`2000-${String(i + 1).padStart(2, "0")}`).slice(0, 3)}
              {!byYear && i % 7 === 0 && i + 1}
              {byYear && <small>{i < elapsed ? compactMoney(slots[i].spent) : "–"}</small>}
            </span>
          ))}
        </div>
      </div>

      {picked === null ? (
        <p className={styles.hint}>
          {byYear ? "Click a month to see where the money went." : "Click a day to see its transactions."}
        </p>
      ) : (
        <Details index={picked} period={period} report={report} colorOf={colorOf} onClose={() => setPicked(null)} />
      )}
    </section>
  );
}
