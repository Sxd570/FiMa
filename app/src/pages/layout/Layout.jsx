import { useState } from "react";
import { Link, Navigate, NavLink, Outlet } from "react-router-dom";
import Icon from "../../components/Icon";
import Logo from "../../components/Logo";
import Menu from "../../components/Menu";
import Settings from "../settings/Settings";
import styles from "./Layout.module.css";
import { endSession, getUserId } from "../../utils/session";

const NAV_ITEMS = [
  { to: "/overview", label: "Dashboard", icon: "dashboard" },
  { to: "/transactions", label: "Transactions", icon: "transactions" },
  { to: "/budgets", label: "Budgets", icon: "budgets" },
  { to: "/goals", label: "Goals", icon: "goals" },
];

/** Header and navigation around every page except login, which it sends you to if you are logged out. */
export default function Layout() {
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [loggedIn, setLoggedIn] = useState(() => Boolean(getUserId()));

  if (!loggedIn) return <Navigate to="/login" replace />;

  const handleLogout = () => {
    endSession();
    setLoggedIn(false);
  };

  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <Link to="/overview" aria-label="FiMa home">
          <Logo />
        </Link>
        <Menu
          label="Account menu"
          icon="user"
          iconSize={20}
          buttonClassName={styles.profileButton}
          items={[
            { label: "Settings", icon: "settings", onSelect: () => setSettingsOpen(true) },
            { label: "Log out", icon: "logout", onSelect: handleLogout },
          ]}
        />
      </header>

      <div className={styles.body}>
        <nav aria-label="Main" className={styles.nav}>
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => (isActive ? `${styles.link} ${styles.linkActive}` : styles.link)}
            >
              <Icon name={item.icon} />
              {item.label}
            </NavLink>
          ))}
        </nav>
        <main className={styles.main}>
          <Outlet />
        </main>
      </div>

      {settingsOpen && <Settings onClose={() => setSettingsOpen(false)} />}
    </div>
  );
}
