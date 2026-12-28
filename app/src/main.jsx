import { createRoot } from "react-dom/client";
import "./styles/global.css";
// Shared component styles load before any page's own module, so a page's
// tweaks to a shared class (same specificity) come later and win.
import "./components/ui.module.css";
import App from "./App.jsx";

createRoot(document.getElementById("root")).render(<App />);
