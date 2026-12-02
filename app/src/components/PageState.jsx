import { CircleAlert, LoaderCircle } from "lucide-react";
import ui from "./ui.module.css";

export function LoadingState({ label = "Loading…" }) {
  return (
    <div className={ui.state} role="status">
      <span className={ui.stateIcon}>
        <LoaderCircle size={22} aria-hidden="true" />
      </span>
      <span className={ui.stateText}>{label}</span>
    </div>
  );
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className={ui.stateDashed} role="alert">
      <span className={ui.stateIcon}>
        <CircleAlert size={22} aria-hidden="true" />
      </span>
      <span className={ui.stateTitle}>Couldn't load this page</span>
      <span className={ui.stateText}>{message}</span>
      {onRetry && (
        <button type="button" className={ui.btnSecondary} onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  );
}
