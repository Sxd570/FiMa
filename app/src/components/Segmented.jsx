import ui from "./ui.module.css";

const STATE_ATTRIBUTE = {
  group: "aria-pressed",
  tablist: "aria-selected",
  radiogroup: "aria-checked",
};
const ITEM_ROLE = { tablist: "tab", radiogroup: "radio" };

/** Row of buttons where one is selected. `options` is [{ value, label }]. */
export default function Segmented({
  label,
  options,
  value,
  onChange,
  role = "group",
  small = false,
  onPage = false,
  className = "",
}) {
  const classes = [ui.segmented, small && ui.segmentedSmall, onPage && ui.segmentedOnPage, className];

  return (
    <div role={role} aria-label={label} className={classes.filter(Boolean).join(" ")}>
      {options.map((option) => {
        const selected = option.value === value;
        return (
          <button
            key={option.value}
            type="button"
            role={ITEM_ROLE[role]}
            {...{ [STATE_ATTRIBUTE[role]]: selected }}
            className={selected ? `${ui.segment} ${ui.segmentOn}` : ui.segment}
            onClick={() => onChange(option.value)}
          >
            {option.label}
          </button>
        );
      })}
    </div>
  );
}
