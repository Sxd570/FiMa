import Alert from "./Alert";
import Modal from "./Modal";
import ui from "./ui.module.css";

/**
 * Modal around a form, with Cancel and a submit button. `onSubmit` gets the
 * form's values by field name. `busy` blocks a second submit; `error` shows above the buttons.
 */
export default function FormModal({ title, subtitle, submitLabel, onClose, onSubmit, busy = false, error, children }) {
  const handleSubmit = (e) => {
    e.preventDefault();
    if (!busy) onSubmit(Object.fromEntries(new FormData(e.currentTarget)));
  };

  return (
    <Modal title={title} subtitle={subtitle} onClose={onClose}>
      <form className={ui.form} onSubmit={handleSubmit}>
        {children}
        {error && <Alert>{error}</Alert>}
        <div className={ui.dialogActions}>
          <button type="button" className={ui.buttonSecondary} onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className={ui.button} disabled={busy}>
            {busy ? "Saving…" : submitLabel}
          </button>
        </div>
      </form>
    </Modal>
  );
}
