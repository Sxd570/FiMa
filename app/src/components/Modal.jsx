import { useEffect, useId, useRef } from "react";
import { createPortal } from "react-dom";
import Icon from "./Icon";
import ui from "./ui.module.css";

const FOCUSABLE = "a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled])";

/**
 * Dimmed backdrop with a centered dialog. Closes on Escape or a click on the
 * backdrop, keeps Tab inside, and returns focus to where it was on close.
 */
export function Overlay({ onClose, width = 440, children, ...dialogProps }) {
  const dialogRef = useRef(null);
  const onCloseRef = useRef(onClose);

  useEffect(() => {
    onCloseRef.current = onClose;
  });

  useEffect(() => {
    const previous = document.activeElement;
    const dialog = dialogRef.current;
    (dialog.querySelector("[data-autofocus]") || dialog).focus();

    const onKey = (e) => {
      if (e.key === "Escape") onCloseRef.current();
      if (e.key !== "Tab") return;
      const items = dialog.querySelectorAll(FOCUSABLE);
      const first = items[0];
      const last = items[items.length - 1];
      if (e.shiftKey && (document.activeElement === first || document.activeElement === dialog)) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    };
    document.addEventListener("keydown", onKey);
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = overflow;
      previous?.focus?.();
    };
  }, []);

  return createPortal(
    <div
      className={ui.overlay}
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        ref={dialogRef}
        role="dialog"
        aria-modal="true"
        tabIndex={-1}
        className={ui.dialog}
        style={{ maxWidth: width }}
        {...dialogProps}
      >
        {children}
      </div>
    </div>,
    document.body
  );
}

/** Dialog with a title, optional subtitle and a close button. */
export default function Modal({ title, subtitle, width, onClose, children }) {
  const titleId = useId();

  return (
    <Overlay onClose={onClose} width={width} aria-labelledby={titleId}>
      <div className={ui.dialogHeader}>
        <div className={ui.dialogHeading}>
          <h2 id={titleId} className={ui.dialogTitle}>
            {title}
          </h2>
          {subtitle && <p className={ui.dialogSubtitle}>{subtitle}</p>}
        </div>
        <button type="button" aria-label="Close" className={ui.dialogClose} onClick={onClose}>
          <Icon name="close" />
        </button>
      </div>
      {children}
    </Overlay>
  );
}
