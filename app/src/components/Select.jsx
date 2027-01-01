import { useId } from "react";
import ui from "./ui.module.css";

/** Small select with its label beside it, or read out only with `hideLabel`. `options` is [{ value, label }]. */
export default function Select({ label, hideLabel = false, options, value, onChange }) {
  const id = useId();

  return (
    <div className={ui.select}>
      {!hideLabel && <label htmlFor={id}>{label}</label>}
      <select
        id={id}
        aria-label={hideLabel ? label : undefined}
        className={ui.input}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </div>
  );
}
