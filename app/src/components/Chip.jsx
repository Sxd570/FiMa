import ui from "./ui.module.css";

/** Small pill. `tone` is ok, warn, over or neutral. */
export default function Chip({ tone = "neutral", children }) {
  return (
    <span className={ui.chip} data-tone={tone}>
      {children}
    </span>
  );
}
