import { useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { Wallet } from "lucide-react";
import styles from "./Auth.module.css";
import ui from "../../components/ui.module.css";
import { loginService, signUpService } from "../../services/auth";
import { knownName, rememberName, useApp } from "../../store/appProvider";
import { apiErrorMessage } from "../../utils/apiError";
import { nameFromEmail } from "../../utils/format";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const MIN_PASSWORD = 8;

/** Log in, or create an account. Both store the user_id the API returns. */
export default function Auth() {
  const { user, login } = useApp();
  const navigate = useNavigate();
  const location = useLocation();
  const [mode, setMode] = useState("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [remember, setRemember] = useState(true);
  const [tried, setTried] = useState(false);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (user) {
    return <Navigate to="/overview" replace />;
  }

  const isSignup = mode === "signup";
  const trimmedEmail = email.trim();
  const nameInvalid = tried && isSignup && !name.trim();
  const emailInvalid = tried && !EMAIL_RE.test(trimmedEmail);
  const passwordInvalid = tried && (isSignup ? password.length < MIN_PASSWORD : password.length === 0);

  const switchMode = () => {
    setMode(isSignup ? "login" : "signup");
    setTried(false);
    setError("");
  };

  const submit = async (e) => {
    e.preventDefault();
    setTried(true);
    setError("");
    const valid =
      EMAIL_RE.test(trimmedEmail) &&
      (isSignup ? password.length >= MIN_PASSWORD && name.trim() : password.length > 0);
    if (!valid) return;

    setSubmitting(true);
    try {
      let userId;
      let displayName;
      if (isSignup) {
        displayName = name.trim();
        ({ user_id: userId } = await signUpService(displayName, trimmedEmail, password));
        rememberName(trimmedEmail, displayName);
      } else {
        ({ user_id: userId } = await loginService(trimmedEmail, password));
        displayName = knownName(trimmedEmail) || nameFromEmail(trimmedEmail);
      }
      login({ userId, email: trimmedEmail, name: displayName }, remember);
      navigate(location.state?.from?.pathname || "/overview", { replace: true });
    } catch (err) {
      const status = err?.response?.status;
      if (!isSignup && status === 401) {
        setError("That email and password don't match. Check them and try again.");
      } else if (isSignup && status === 409) {
        setError("An account with this email already exists. Log in instead.");
      } else {
        setError(apiErrorMessage(err, isSignup ? "Couldn't create your account. Please try again." : "Couldn't log you in. Please try again."));
      }
      setSubmitting(false);
    }
  };

  return (
    <div className={styles.page}>
      <div className={styles.brand}>
        <span className={styles.brandMark}>
          <Wallet size={22} aria-hidden="true" />
        </span>
        <span className={styles.brandName}>FiMa</span>
      </div>

      <main className={styles.card}>
        <form className={styles.form} onSubmit={submit} noValidate aria-labelledby="auth-title">
          <div className={styles.heading}>
            <h1 id="auth-title" className={styles.title}>
              {isSignup ? "Create your account" : "Log in to your account"}
            </h1>
            <p className={styles.subtitle}>
              {isSignup ? "Track spending, budgets and goals in one place." : "Welcome back. Enter your details to continue."}
            </p>
          </div>

          {isSignup && (
            <div className={ui.field}>
              <label htmlFor="name" className={ui.label}>
                Name
              </label>
              <input
                id="name"
                type="text"
                autoComplete="name"
                placeholder="Your name"
                className={nameInvalid ? ui.inputInvalid : ui.input}
                value={name}
                onChange={(e) => setName(e.target.value)}
                aria-invalid={nameInvalid}
                aria-describedby={nameInvalid ? "name-err" : undefined}
              />
              {nameInvalid && (
                <span id="name-err" className={ui.fieldError}>
                  Enter your name.
                </span>
              )}
            </div>
          )}

          <div className={ui.field}>
            <label htmlFor="email" className={ui.label}>
              Email
            </label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              className={emailInvalid ? ui.inputInvalid : ui.input}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              aria-invalid={emailInvalid}
              aria-describedby={emailInvalid ? "email-err" : undefined}
            />
            {emailInvalid && (
              <span id="email-err" className={ui.fieldError}>
                Enter a valid email address, like name@example.com.
              </span>
            )}
          </div>

          <div className={ui.field}>
            <label htmlFor="password" className={ui.label}>
              Password
            </label>
            <div className={styles.passwordWrap}>
              <input
                id="password"
                type={showPassword ? "text" : "password"}
                autoComplete={isSignup ? "new-password" : "current-password"}
                placeholder={isSignup ? `At least ${MIN_PASSWORD} characters` : "Enter your password"}
                className={`${passwordInvalid ? ui.inputInvalid : ui.input} ${styles.passwordInput}`}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                aria-invalid={passwordInvalid}
                aria-describedby={passwordInvalid ? "pw-err" : undefined}
              />
              <button
                type="button"
                className={styles.showButton}
                onClick={() => setShowPassword((s) => !s)}
                aria-label={showPassword ? "Hide password" : "Show password"}
                aria-pressed={showPassword}
              >
                {showPassword ? "Hide" : "Show"}
              </button>
            </div>
            {passwordInvalid && (
              <span id="pw-err" className={ui.fieldError}>
                {isSignup ? `Use at least ${MIN_PASSWORD} characters.` : "Enter your password."}
              </span>
            )}
          </div>

          <label className={styles.remember}>
            <input type="checkbox" checked={remember} onChange={() => setRemember((r) => !r)} />
            Keep me logged in on this device
          </label>

          {error && (
            <p role="alert" className={ui.formError}>
              {error}
            </p>
          )}

          <button type="submit" className={`${ui.btnPrimary} ${styles.submit}`} disabled={submitting}>
            {submitting ? (isSignup ? "Creating account…" : "Logging in…") : isSignup ? "Create account" : "Log in"}
          </button>
        </form>
      </main>

      <p className={styles.switch}>
        {isSignup ? "Already have an account?" : "Don't have an account?"}{" "}
        <button type="button" className={styles.switchButton} onClick={switchMode}>
          {isSignup ? "Log in" : "Sign up"}
        </button>
      </p>
    </div>
  );
}
