import ui from "./ui.module.css";

/** Page title and subtitle, with the page's actions on the right. */
export default function PageHeader({ title, subtitle, children }) {
  return (
    <header className={ui.pageHeader}>
      <div className={ui.pageHeading}>
        <h1 className={ui.pageTitle}>{title}</h1>
        <p className={ui.pageSubtitle}>{subtitle}</p>
      </div>
      <div className={ui.pageActions}>{children}</div>
    </header>
  );
}
