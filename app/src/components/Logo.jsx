import styles from "./Logo.module.css";

/** `onDeep` is the version for the deep accent panel on the login page. */
export default function Logo({ onDeep = false }) {
  return (
    <span className={onDeep ? `${styles.logo} ${styles.onDeep}` : styles.logo}>
      <span aria-hidden="true" className={styles.mark}>
        F
      </span>
      FiMa
    </span>
  );
}
