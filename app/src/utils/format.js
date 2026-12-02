const MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

const pad = (n) => String(n).padStart(2, "0");

/** ₹1,23,456 — amounts are whole numbers in the database, so round for display. */
export function formatMoney(value) {
  return "₹" + Math.round(Number(value) || 0).toLocaleString("en-IN");
}

/** "+₹500" for income, "−₹500" for expenses. */
export function formatSigned(value, isIncome) {
  return (isIncome ? "+" : "−") + formatMoney(Math.abs(value));
}

export function todayISO() {
  const d = new Date();
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/** Current month as "YYYY-MM". */
export function currentMonth() {
  return todayISO().slice(0, 7);
}

function parseMonth(ym) {
  const [y, m] = String(ym).split("-").map((p) => parseInt(p, 10));
  return { y, m };
}

export function shiftMonth(ym, delta) {
  const { y, m } = parseMonth(ym);
  const d = new Date(y, m - 1 + delta, 1);
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}`;
}

export function daysInMonth(ym) {
  const { y, m } = parseMonth(ym);
  return new Date(y, m, 0).getDate();
}

/** "November 2026" */
export function monthLabel(ym) {
  const { y, m } = parseMonth(ym);
  return new Date(y, m - 1, 1).toLocaleString("en-US", { month: "long", year: "numeric" });
}

/** Date filters for the transactions API: the whole month, inclusive. */
export function monthRange(ym) {
  return { from_date: `${ym}-01`, to_date: `${ym}-${pad(daysInMonth(ym))}` };
}

/** Days left in the month including today; the whole month if it's in the future, 0 if it's past. */
export function daysLeftInMonth(ym) {
  const now = currentMonth();
  if (ym < now) return 0;
  if (ym > now) return daysInMonth(ym);
  return daysInMonth(ym) - new Date().getDate() + 1;
}

function parseDate(iso) {
  const [y, m, d] = String(iso).split("-").map((p) => parseInt(p, 10));
  return new Date(y, m - 1, d);
}

function relativeDay(iso) {
  const today = todayISO();
  if (iso === today) return "Today";
  const y = new Date();
  y.setDate(y.getDate() - 1);
  if (iso === `${y.getFullYear()}-${pad(y.getMonth() + 1)}-${pad(y.getDate())}`) return "Yesterday";
  return null;
}

/** "Today", "Yesterday" or "12 Apr". */
export function shortDate(iso) {
  const rel = relativeDay(iso);
  if (rel) return rel;
  const d = parseDate(iso);
  return `${d.getDate()} ${MONTHS_SHORT[d.getMonth()]}`;
}

/** "Today · Saturday, 28 Nov" or "Sunday, 12 Apr". */
export function dayHeading(iso) {
  const d = parseDate(iso);
  const base = `${WEEKDAYS[d.getDay()]}, ${d.getDate()} ${MONTHS_SHORT[d.getMonth()]}`;
  const rel = relativeDay(iso);
  return rel ? `${rel} · ${base}` : base;
}

export function greeting() {
  const h = new Date().getHours();
  if (h < 12) return "Good morning";
  if (h < 17) return "Good afternoon";
  return "Good evening";
}

/** Best-effort display name from an email address: "salman.khan@x.com" → "Salman". */
export function nameFromEmail(email) {
  const local = String(email || "").split("@")[0].split(/[._\-+]/)[0];
  return local ? local.charAt(0).toUpperCase() + local.slice(1) : "there";
}
