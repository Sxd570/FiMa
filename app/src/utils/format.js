const MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

const pad = (n) => String(n).padStart(2, "0");

/** ₹1,23,456 — amounts are whole numbers in the database, so round for display. */
export function formatMoney(value) {
  const amount = Math.round(Number(value) || 0);
  return `${amount < 0 ? "−" : ""}₹${Math.abs(amount).toLocaleString("en-IN")}`;
}

/** Whole-number share of a total, 0 when there is no total. */
export function percentOf(part, total) {
  return total ? Math.round((part / total) * 100) : 0;
}

function parseMonth(ym) {
  const [y, m] = String(ym).split("-").map(Number);
  return { y, m };
}

/** Today as "YYYY-MM-DD", in local time. */
export function todayISO() {
  const d = new Date();
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/** First and last day of a "YYYY-MM" month. */
export function monthRange(ym) {
  const { y, m } = parseMonth(ym);
  return { from: `${ym}-01`, to: `${ym}-${pad(new Date(y, m, 0).getDate())}` };
}

/** Moves "YYYY-MM" by a number of months. */
export function shiftMonth(ym, delta) {
  const { y, m } = parseMonth(ym);
  const d = new Date(y, m - 1 + delta, 1);
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}`;
}

/** "November" */
export function monthName(ym) {
  const { y, m } = parseMonth(ym);
  return new Date(y, m - 1, 1).toLocaleString("en-US", { month: "long" });
}

/** "November 2026" */
export function monthLabel(ym) {
  return `${monthName(ym)} ${parseMonth(ym).y}`;
}

/** "27 Nov" */
export function shortDate(iso) {
  const [, m, d] = String(iso).split("-").map(Number);
  return `${d} ${MONTHS_SHORT[m - 1]}`;
}

/** "27 Nov 2026" */
export function fullDate(iso) {
  return `${shortDate(iso)} ${String(iso).slice(0, 4)}`;
}

/** Months from one date or month to another, below 0 if it is earlier. */
export function monthsBetween(from, to) {
  const a = parseMonth(from);
  const b = parseMonth(to);
  return (b.y - a.y) * 12 + b.m - a.m;
}

/** "Nov 2026" */
export function shortMonth(ym) {
  const { y, m } = parseMonth(ym);
  return `${MONTHS_SHORT[m - 1]} ${y}`;
}

/** "Friday" */
export function weekdayName(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d).toLocaleString("en-US", { weekday: "long" });
}

/** "₹950", "₹24.1k", "₹1.5L" or "₹2Cr", for where there is little room. */
export function compactMoney(value) {
  const [size, unit] = [[1e7, "Cr"], [1e5, "L"], [1e3, "k"]].find(([n]) => value >= n) ?? [1, ""];
  return `₹${Number((value / size).toFixed(size === 1 ? 0 : 1))}${unit}`;
}
