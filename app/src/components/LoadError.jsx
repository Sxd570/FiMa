import Alert from "./Alert";
import ui from "./ui.module.css";

/** Shown in place of content that couldn't be loaded. */
export default function LoadError({ message, onRetry }) {
  return (
    <div className={ui.loadError}>
      <Alert>{message}</Alert>
      <button type="button" className={ui.buttonSecondary} onClick={onRetry}>
        Try again
      </button>
    </div>
  );
}
