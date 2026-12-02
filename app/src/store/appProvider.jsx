import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import { Check } from "lucide-react";
import ui from "../components/ui.module.css";
import { currentMonth } from "../utils/format";

const USER_KEY = "fima.user";
const NAMES_KEY = "fima.names";

const AppContext = createContext(null);

function readStoredUser() {
  try {
    const raw = localStorage.getItem(USER_KEY) ?? sessionStorage.getItem(USER_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

/**
 * The login API only returns a user_id, so remember the name someone signed
 * up with on this browser and reuse it when they log in again.
 */
export function rememberName(email, name) {
  try {
    const names = JSON.parse(localStorage.getItem(NAMES_KEY) || "{}");
    names[email.toLowerCase()] = name;
    localStorage.setItem(NAMES_KEY, JSON.stringify(names));
  } catch {
    // Storage unavailable: the name falls back to the email.
  }
}

export function knownName(email) {
  try {
    return JSON.parse(localStorage.getItem(NAMES_KEY) || "{}")[email.toLowerCase()] || null;
  } catch {
    return null;
  }
}

export function AppProvider({ children }) {
  const [user, setUser] = useState(readStoredUser);
  // One month shared by Overview, Transactions and Budgets.
  const [month, setMonth] = useState(currentMonth);
  // Bumped after a change made outside a page (e.g. the header's Add transaction) so pages refetch.
  const [refreshKey, setRefreshKey] = useState(0);
  const [toast, setToast] = useState(null);
  const toastTimer = useRef(null);

  const login = useCallback((nextUser, remember) => {
    try {
      localStorage.removeItem(USER_KEY);
      sessionStorage.removeItem(USER_KEY);
      (remember ? localStorage : sessionStorage).setItem(USER_KEY, JSON.stringify(nextUser));
    } catch {
      // Storage unavailable: stay logged in for this tab only.
    }
    setUser(nextUser);
  }, []);

  const logout = useCallback(() => {
    try {
      localStorage.removeItem(USER_KEY);
      sessionStorage.removeItem(USER_KEY);
    } catch {
      // Nothing stored.
    }
    setUser(null);
  }, []);

  const showToast = useCallback((message) => {
    clearTimeout(toastTimer.current);
    setToast(message);
    toastTimer.current = setTimeout(() => setToast(null), 3500);
  }, []);

  useEffect(() => () => clearTimeout(toastTimer.current), []);

  const refresh = useCallback(() => setRefreshKey((k) => k + 1), []);

  const value = useMemo(
    () => ({ user, login, logout, month, setMonth, refreshKey, refresh, showToast }),
    [user, login, logout, month, refreshKey, refresh, showToast]
  );

  return (
    <AppContext.Provider value={value}>
      {children}
      {toast && (
        <div role="status" className={ui.toast}>
          <Check size={18} strokeWidth={2.4} color="#47CD89" aria-hidden="true" />
          <span>{toast}</span>
        </div>
      )}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside <AppProvider>");
  return ctx;
}
