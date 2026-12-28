import { useState } from "react";
import Icon from "../../components/Icon";
import Modal from "../../components/Modal";
import Segmented from "../../components/Segmented";
import ui from "../../components/ui.module.css";
import styles from "./Settings.module.css";
import { buildMcpConfig } from "./mcpConfig";
import { MCP_URL } from "../../env";
import { getTheme, setTheme } from "../../utils/theme";
import { getUserId } from "../../utils/session";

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

/** Numbered setup steps per AI app, with the logged-in user's id filled into the commands. */
function setupSteps(userId) {
  return {
    desktop: {
      note: "Claude Desktop’s custom connectors go through Anthropic’s cloud, so they can’t reach a localhost address. Connect through mcp-remote instead, which needs Node.js installed.",
      steps: [
        <>
          Open <strong>Settings → Developer → Edit Config</strong>, or edit{" "}
          <code>claude_desktop_config.json</code> yourself (macOS:{" "}
          <code>{"~/Library/Application Support/Claude/"}</code>, Windows: <code>{"%APPDATA%\\Claude\\"}</code>).
        </>,
        <>
          Add this inside <code>mcpServers</code>, then save:
          <pre className={styles.stepsBlock}>{`"fima": {
  "command": "npx",
  "args": [
    "-y", "mcp-remote",
    "${MCP_URL}",
    "--header", "X-User-ID: ${userId}"
  ]
}`}</pre>
        </>,
        <>Fully quit Claude Desktop and open it again.</>,
      ],
    },
    code: {
      steps: [
        <>
          In your project, run:
          <pre className={styles.stepsBlock}>{`claude mcp add --transport http fima \\
  ${MCP_URL} \\
  --header "X-User-ID: ${userId}"`}</pre>
        </>,
        <>
          Add <code>--scope user</code> to use FiMa in every project instead of only this one.
        </>,
        <>
          Confirm with <code>claude mcp list</code>, or <code>/mcp</code> inside Claude Code.
        </>,
      ],
      footer: (
        <>
          Or paste the configuration from the Plugin section into <code>.mcp.json</code>, adding{" "}
          <code>&quot;type&quot;: &quot;http&quot;</code> to the <code>fima</code> entry.
        </>
      ),
    },
    other: {
      steps: [
        <>
          Use any MCP client that supports <strong>Streamable HTTP</strong>.
        </>,
        <>
          Point it at <code>{MCP_URL}</code> and send the <code>X-User-ID</code> header, as in the
          configuration from the Plugin section.
        </>,
      ],
    },
  };
}

function ThemeSection() {
  const [theme, setThemeState] = useState(getTheme);

  const handleTheme = (next) => {
    setTheme(next);
    setThemeState(next);
  };

  return (
    <Segmented
      role="radiogroup"
      label="Theme"
      options={THEMES}
      value={theme}
      onChange={handleTheme}
      className={styles.segmented}
    />
  );
}

function PluginSection() {
  const [copyLabel, setCopyLabel] = useState("Copy");
  const mcpConfig = buildMcpConfig(getUserId());

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(mcpConfig);
      setCopyLabel("Copied");
    } catch {
      setCopyLabel("Couldn’t copy");
    }
  };

  return (
    <>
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
    </>
  );
}

function GuideSection() {
  const [aiApp, setAiApp] = useState("desktop");
  const { note, steps, footer } = setupSteps(getUserId())[aiApp];

  return (
    <>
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
        {note && <p className={styles.stepsNote}>{note}</p>}
        <ol className={styles.stepsList}>
          {steps.map((step, index) => (
            <li key={index}>{step}</li>
          ))}
        </ol>
        {footer && <p className={styles.stepsNote}>{footer}</p>}
      </div>
    </>
  );
}

const SECTIONS = [
  { id: "theme", label: "Theme", icon: "sun", text: "Choose how FiMa looks.", Content: ThemeSection },
  {
    id: "plugin",
    label: "Plugin",
    icon: "plug",
    text: "Connect FiMa to an AI assistant through MCP.",
    Content: PluginSection,
  },
  {
    id: "guide",
    label: "Guide to connect",
    icon: "guide",
    text: "Add FiMa to the AI app you use.",
    Content: GuideSection,
  },
];

/** Dialog with the list of sections on the left and the chosen one on the right. */
export default function Settings({ onClose }) {
  const [sectionId, setSectionId] = useState("theme");
  const { label, text, Content } = SECTIONS.find((section) => section.id === sectionId);

  return (
    <Modal title="Settings" width={860} onClose={onClose}>
      <div className={styles.layout}>
        <nav aria-label="Settings" className={styles.nav}>
          {SECTIONS.map((section) => (
            <button
              key={section.id}
              type="button"
              aria-current={section.id === sectionId ? "true" : undefined}
              className={styles.navItem}
              onClick={() => setSectionId(section.id)}
            >
              <Icon name={section.icon} />
              {section.label}
            </button>
          ))}
        </nav>

        <section key={sectionId} aria-label={label} className={styles.section}>
          <div className={styles.heading}>
            <h3>{label}</h3>
            <p>{text}</p>
          </div>
          <Content />
        </section>
      </div>
    </Modal>
  );
}
