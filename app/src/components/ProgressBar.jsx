import ui from "./ui.module.css";

/** Decorative bar: the percentage is always written next to it. `tone` is ok, warn, over or light. */
export default function ProgressBar({ percent, tone = "ok", thin = false }) {
  return (
    <div aria-hidden="true" data-tone={tone} className={thin ? `${ui.bar} ${ui.barThin}` : ui.bar}>
      <div className={ui.barFill} style={{ width: `${Math.min(percent, 100)}%` }} />
    </div>
  );
}
