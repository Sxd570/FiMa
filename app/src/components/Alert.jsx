import Icon from "./Icon";
import ui from "./ui.module.css";

/** Error message box, read out as soon as it appears. */
export default function Alert({ children }) {
  return (
    <div role="alert" className={ui.alert}>
      <Icon name="alert" />
      <span>{children}</span>
    </div>
  );
}
