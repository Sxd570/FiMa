import { useEffect, useRef, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate, useSearchParams } from "react-router-dom";
import { ArrowLeftRight, House, LogOut, PieChart, Plus, Search, Sparkles, Target, Wallet } from "lucide-react";
import styles from "./Dashboard.module.css";
import ui from "../../components/ui.module.css";
import AddTransactionDialog from "../../components/AddTransactionDialog";
import { useApp } from "../../store/appProvider";

const MENU = [
  { to: "/overview", label: "Overview", icon: House },
  { to: "/transactions", label: "Transactions", icon: ArrowLeftRight },
  { to: "/budgets", label: "Budgets", icon: PieChart },
  { to: "/goals", label: "Goals", icon: Target },
];

const navClass = ({ isActive }) => (isActive ? `${styles.navItem} ${styles.navItemActive}` : styles.navItem);

/** Sidebar, header and the page for the current route. */
export default function Dashboard() {
  const { user, logout, refresh, showToast } = useApp();
  const location = useLocation();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const [menuOpen, setMenuOpen] = useState(false);
  const [addOpen, setAddOpen] = useState(false);
  const [searchDraft, setSearchDraft] = useState("");
  const menuRef = useRef(null);

  const onTransactions = location.pathname === "/transactions";
  const isPenny = location.pathname === "/penny";
  // On Transactions the search box filters the list live (kept in the URL as ?q=);
  // elsewhere it's a draft that opens Transactions with the query.
  const query = onTransactions ? searchParams.get("q") || "" : searchDraft;

  const onSearchChange = (e) => {
    const value = e.target.value;
    if (onTransactions) {
      setSearchParams(value ? { q: value } : {}, { replace: true });
    } else {
      setSearchDraft(value);
    }
  };

  const onSearchSubmit = (e) => {
    e.preventDefault();
    if (!onTransactions) {
      const q = searchDraft.trim();
      setSearchDraft("");
      navigate(q ? `/transactions?q=${encodeURIComponent(q)}` : "/transactions");
    }
  };

  useEffect(() => {
    if (!menuOpen) return undefined;
    const onPointer = (e) => {
      if (!menuRef.current?.contains(e.target)) setMenuOpen(false);
    };
    const onKey = (e) => {
      if (e.key === "Escape") setMenuOpen(false);
    };
    document.addEventListener("mousedown", onPointer);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onPointer);
      document.removeEventListener("keydown", onKey);
    };
  }, [menuOpen]);

  const onLogout = () => {
    setMenuOpen(false);
    logout();
    navigate("/login", { replace: true });
  };

  const initial = (user.name || user.email || "?").charAt(0).toUpperCase();

  return (
    <div className={isPenny ? `${styles.shell} ${styles.shellFixed}` : styles.shell}>
      <nav aria-label="Main" className={styles.sidebar}>
        <div className={styles.brand}>
          <span className={styles.brandMark}>
            <Wallet size={18} aria-hidden="true" />
          </span>
          <span className={styles.brandName}>FiMa</span>
        </div>

        <div className={styles.navGroup}>
          <span className={styles.navLabel}>Menu</span>
          {MENU.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} className={navClass}>
              <Icon size={20} strokeWidth={1.8} aria-hidden="true" />
              {label}
            </NavLink>
          ))}
        </div>

        <div className={styles.navGroup}>
          <span className={styles.navLabel}>Assistant</span>
          <NavLink to="/penny" className={navClass}>
            <Sparkles size={20} strokeWidth={1.8} aria-hidden="true" />
            Ask Penny
          </NavLink>
        </div>
      </nav>

      <div className={styles.content}>
        <header className={styles.header}>
          <form role="search" className={styles.search} onSubmit={onSearchSubmit}>
            <label htmlFor="app-search" className="visually-hidden">
              Search transactions
            </label>
            <Search size={18} strokeWidth={2} className={styles.searchIcon} aria-hidden="true" />
            <input
              id="app-search"
              type="search"
              placeholder="Search transactions"
              className={styles.searchInput}
              value={query}
              onChange={onSearchChange}
            />
          </form>

          <div className={styles.headerActions}>
            {!isPenny && (
              <button type="button" className={ui.btnPrimary} onClick={() => setAddOpen(true)}>
                <Plus size={18} strokeWidth={2.2} aria-hidden="true" />
                Add transaction
              </button>
            )}

            <div className={styles.account} ref={menuRef}>
              <button
                type="button"
                className={styles.avatar}
                aria-haspopup="menu"
                aria-expanded={menuOpen}
                aria-label="Account menu"
                onClick={() => setMenuOpen((open) => !open)}
              >
                {initial}
              </button>
              {menuOpen && (
                <div role="menu" aria-label="Account" className={styles.menu}>
                  <div className={styles.menuHeader}>
                    <span className={styles.menuName}>{user.name}</span>
                    <span className={styles.menuEmail}>{user.email}</span>
                  </div>
                  <button type="button" role="menuitem" className={styles.menuLogout} onClick={onLogout}>
                    <LogOut size={16} aria-hidden="true" />
                    Log out
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className={isPenny ? styles.mainFull : styles.main}>
          <Outlet />
        </main>
      </div>

      {addOpen && (
        <AddTransactionDialog
          onClose={() => setAddOpen(false)}
          onSaved={() => {
            setAddOpen(false);
            refresh();
            showToast("Transaction added");
          }}
        />
      )}
    </div>
  );
}
