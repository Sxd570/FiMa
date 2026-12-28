import { useId, useState } from "react";
import Icon from "./Icon";
import ui from "./ui.module.css";

/**
 * Label above an input, or above a select when `children` holds its options.
 * A password input gets a button that shows or hides the text. Other props go to the control.
 */
export default function Field({ label, optional, hint, className = "", controlClassName = "", children, ...control }) {
  const id = useId();
  const [revealed, setRevealed] = useState(false);
  const isPassword = control.type === "password";

  const props = {
    id,
    className: `${ui.input} ${controlClassName}`,
    "aria-describedby": hint ? `${id}-hint` : undefined,
    ...control,
    // Showing the password swaps the input type; everything else stays the same.
    type: isPassword && revealed ? "text" : control.type,
  };

  let control_;
  if (children) {
    control_ = <select {...props}>{children}</select>;
  } else if (isPassword) {
    control_ = (
      <div className={ui.inputWrap}>
        <input {...props} />
        <button
          type="button"
          className={ui.revealButton}
          aria-label={revealed ? "Hide password" : "Show password"}
          aria-pressed={revealed}
          onClick={() => setRevealed((shown) => !shown)}
        >
          <Icon name={revealed ? "eye-off" : "eye"} />
        </button>
      </div>
    );
  } else {
    control_ = <input {...props} />;
  }

  return (
    <div className={`${ui.field} ${className}`}>
      <label htmlFor={id} className={ui.label}>
        {label}
        {optional && <span className={ui.optional}> (optional)</span>}
      </label>
      {control_}
      {hint && (
        <span id={`${id}-hint`} className={ui.hint} aria-live="polite">
          {hint}
        </span>
      )}
    </div>
  );
}
