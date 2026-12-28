import { useId } from "react";
import Alert from "./Alert";
import { Overlay } from "./Modal";
import Icon from "./Icon";
import ui from "./ui.module.css";

/** Asks before something is deleted. Cancel has focus, so Enter is safe. */
export default function ConfirmDelete({ title, text, confirmLabel, busy = false, error, onClose, onConfirm }) {
  const id = useId();

  return (
    <Overlay
      onClose={onClose}
      role="alertdialog"
      aria-labelledby={`${id}-title`}
      aria-describedby={`${id}-text`}
    >
      <div className={ui.dangerBadge}>
        <Icon name="trash" size={20} />
      </div>
      <div className={ui.confirmBody}>
        <h2 id={`${id}-title`} className={ui.confirmTitle}>
          {title}
        </h2>
        <p id={`${id}-text`} className={ui.confirmText}>
          {text}
        </p>
      </div>
      {error && <Alert>{error}</Alert>}
      <div className={ui.dialogActions}>
        <button type="button" data-autofocus className={ui.buttonSecondary} onClick={onClose}>
          Cancel
        </button>
        <button type="button" className={ui.buttonDanger} disabled={busy} onClick={onConfirm}>
          {busy ? "Deleting…" : confirmLabel}
        </button>
      </div>
    </Overlay>
  );
}
