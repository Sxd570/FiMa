import { useState } from "react";
import Icon from "../../components/Icon";
import Modal from "../../components/Modal";
import Segmented from "../../components/Segmented";
import ui from "../../components/ui.module.css";
import styles from "./Settings.module.css";
import { mcpConfig } from "./mcpConfig";
import { getTheme, setTheme } from "../../utils/theme";

const THEMES = [
  {
    value: "light",
    label: (
      <>
        <Icon name="sun" size={16} />
        Light
      </>
    ),
  },
  {
    value: "dark",
    label: (
      <>
        <Icon name="moon" size={16} />
        Dark
      </>
    ),
  },
];

const AI_APPS = [
  { value: "desktop", label: "Claude Desktop" },
  { value: "code", label: "Claude Code" },
  { value: "other", label: "Other apps" },
];

export default function Settings({ onClose }) {
  const [theme, setThemeState] = useState(getTheme);
  const [aiApp, setAiApp] = useState("desktop");
  const [copyLabel, setCopyLabel] = useState("Copy");

  const handleTheme = (next) => {
    setTheme(next);
    setThemeState(next);
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(mcpConfig);
      setCopyLabel("Copied");
    } catch {
      setCopyLabel("Couldn’t copy");
    }
  };

  return (
    <Modal title="Settings" width={560} onClose={onClose}>
      <section className={styles.section}>
        <div className={styles.heading}>
          <h3>Theme</h3>
          <p>Choose how FiMa looks.</p>
        </div>
        <Segmented
          role="radiogroup"
          label="Theme"
          options={THEMES}
          value={theme}
          onChange={handleTheme}
          className={styles.segmented}
        />
      </section>

      <section className={styles.section}>
        <div className={styles.heading}>
          <h3>Plugin</h3>
          <p>Connect FiMa to an AI assistant through MCP.</p>
        </div>
        <div className={styles.configHeader}>
          <label htmlFor="mcp-config" className={ui.label}>
            MCP configuration
          </label>
          <button type="button" className={`${ui.buttonSecondary} ${styles.copy}`} onClick={handleCopy}>
            <Icon name="copy" size={14} />
            <span aria-live="polite">{copyLabel}</span>
          </button>
        </div>
        <textarea id="mcp-config" readOnly spellCheck="false" value={mcpConfig} className={styles.config} />

        <h4 className={styles.appsTitle}>Add it to your AI app</h4>
        <Segmented
          role="tablist"
          label="AI app"
          options={AI_APPS}
          value={aiApp}
          onChange={setAiApp}
          className={styles.segmented}
        />
        <div role="tabpanel" className={styles.steps}>
          <strong>Setup steps for {AI_APPS.find((app) => app.value === aiApp).label}</strong>
          <span>Step-by-step setup instructions will go here.</span>
        </div>
      </section>

      <div className={ui.dialogActions}>
        <button type="button" className={ui.button} onClick={onClose}>
          Done
        </button>
      </div>
    </Modal>
  );
}
