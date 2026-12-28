import ui from "./ui.module.css";

/** Dashed box for a list with nothing in it, or one that is still loading. */
export default function Notice({ title, children }) {
  return (
    <div className={ui.notice}>
      {title && <strong>{title}</strong>}
      <span>{children}</span>
    </div>
  );
}
