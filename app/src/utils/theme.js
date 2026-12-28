const THEME_KEY = "fima.theme";

/** The theme lives on <html data-theme>; index.html restores it before the first paint. */
export function getTheme() {
  return document.documentElement.dataset.theme === "light" ? "light" : "dark";
}

export function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  try {
    localStorage.setItem(THEME_KEY, theme);
  } catch {
    // Storage unavailable: the theme lasts until the page reloads.
  }
}
