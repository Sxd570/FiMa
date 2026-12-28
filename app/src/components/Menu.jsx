import { useEffect, useRef, useState } from "react";
import Icon from "./Icon";
import ui from "./ui.module.css";

/**
 * Icon button that opens a small menu below it.
 * `items` is [{ label, icon, danger, onSelect }].
 */
export default function Menu({ label, icon, iconSize, items, className = "", buttonClassName }) {
  const [open, setOpen] = useState(false);
  const rootRef = useRef(null);
  const buttonRef = useRef(null);
  const menuRef = useRef(null);

  useEffect(() => {
    if (!open) return undefined;
    // Near the end of a scroll area the menu would open out of sight.
    menuRef.current.scrollIntoView({ block: "nearest" });
    const onPointer = (e) => {
      if (!rootRef.current.contains(e.target)) setOpen(false);
    };
    const onKey = (e) => {
      if (e.key !== "Escape") return;
      setOpen(false);
      buttonRef.current.focus();
    };
    document.addEventListener("mousedown", onPointer);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onPointer);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  const select = (item) => {
    setOpen(false);
    // Focus the button first, so a dialog opened by the item returns focus here.
    buttonRef.current.focus();
    item.onSelect();
  };

  return (
    <div ref={rootRef} className={`${ui.menuRoot} ${className}`}>
      <button
        ref={buttonRef}
        type="button"
        aria-label={label}
        aria-haspopup="menu"
        aria-expanded={open}
        className={buttonClassName}
        onClick={() => setOpen(!open)}
      >
        <Icon name={icon} size={iconSize} />
      </button>
      {open && (
        <div ref={menuRef} role="menu" aria-label={label} className={ui.menu}>
          {items.map((item) => (
            <button
              key={item.label}
              type="button"
              role="menuitem"
              className={item.danger ? `${ui.menuItem} ${ui.menuItemDanger}` : ui.menuItem}
              onClick={() => select(item)}
            >
              <Icon name={item.icon} size={16} />
              {item.label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
