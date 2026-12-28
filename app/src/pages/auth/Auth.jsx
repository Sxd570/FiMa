import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import Alert from "../../components/Alert";
import Field from "../../components/Field";
import Logo from "../../components/Logo";
import Segmented from "../../components/Segmented";
import useSubmit from "../../hooks/useSubmit";
import ui from "../../components/ui.module.css";
import styles from "./Auth.module.css";
import { forgotPasswordService, loginService, signUpService } from "../../services/auth";
import { EMAIL_INPUT, NAME_INPUT, NEW_PASSWORD_INPUT, USER_NAME_MAX } from "../../utils/limits";
import { getUserId, startSession } from "../../utils/session";

const TABS = [
  { value: "login", label: "Log in" },
  { value: "signup", label: "Sign up" },
];

const COPY = {
  login: {
    heading: "Welcome back",
    subheading: "Log in to see this month’s budgets.",
    submit: "Log in",
    busy: "Logging in…",
    fallback: "Couldn’t log you in. Please try again.",
  },
  signup: {
    heading: "Create your account",
    subheading: "It takes less than a minute.",
    submit: "Create account",
    busy: "Creating account…",
    fallback: "Couldn’t create your account. Try a different name, or try again later.",
  },
};

/** `mode` is "login" or "signup". Signing up also logs the new user in. */
function AuthForm({ mode, onForgot }) {
  const navigate = useNavigate();
  const copy = COPY[mode];
  const signup = mode === "signup";

  const { busy, error, submit } = useSubmit(
    async ({ name, email, password }) => {
      const user = signup ? await signUpService(name.trim(), email, password) : await loginService(email, password);
      startSession(user.user_id);
    },
    () => navigate("/overview", { replace: true }),
    copy.fallback
  );

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!busy) submit(Object.fromEntries(new FormData(e.currentTarget)));
  };

  return (
    <form className={styles.form} onSubmit={handleSubmit}>
      <div className={styles.heading}>
        <h2>{copy.heading}</h2>
        <p>{copy.subheading}</p>
      </div>

      {error && <Alert>{error}</Alert>}

      <div className={styles.fields}>
        {signup && (
          <Field
            label="Name"
            name="name"
            {...NAME_INPUT}
            maxLength={USER_NAME_MAX}
            autoComplete="name"
            placeholder="Your name"
          />
        )}
        <Field label="Email" name="email" {...EMAIL_INPUT} autoComplete="email" placeholder="you@example.com" />
        <Field
          label="Password"
          name="password"
          type="password"
          required
          {...(signup && NEW_PASSWORD_INPUT)}
          autoComplete={signup ? "new-password" : "current-password"}
          placeholder="••••••••"
        />
      </div>

      <button type="submit" className={`${ui.button} ${styles.submit}`} disabled={busy}>
        {busy ? copy.busy : copy.submit}
      </button>

      {!signup && (
        <button type="button" className={styles.linkButton} onClick={onForgot}>
          Forgot your password?
        </button>
      )}
    </form>
  );
}

/** Resets the password for an email, then points back to log in. */
function ResetForm({ onBack }) {
  const [done, setDone] = useState(false);

  const { busy, error, submit } = useSubmit(
    ({ email, password }) => forgotPasswordService(email, password),
    () => setDone(true),
    "Couldn’t reset your password. Please try again."
  );

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!busy) submit(Object.fromEntries(new FormData(e.currentTarget)));
  };

  if (done) {
    return (
      <div className={styles.form}>
        <div className={styles.heading}>
          <h2>Password updated</h2>
          <p>Log in with your new password.</p>
        </div>
        <button type="button" className={`${ui.button} ${styles.submit}`} onClick={onBack}>
          Back to log in
        </button>
      </div>
    );
  }

  return (
    <form className={styles.form} onSubmit={handleSubmit}>
      <div className={styles.heading}>
        <h2>Reset your password</h2>
        <p>Enter your email and a new password.</p>
      </div>

      {error && <Alert>{error}</Alert>}

      <div className={styles.fields}>
        <Field label="Email" name="email" {...EMAIL_INPUT} autoComplete="email" placeholder="you@example.com" />
        <Field
          label="New password"
          name="password"
          type="password"
          required
          {...NEW_PASSWORD_INPUT}
          autoComplete="new-password"
          placeholder="••••••••"
        />
      </div>

      <button type="submit" className={`${ui.button} ${styles.submit}`} disabled={busy}>
        {busy ? "Resetting…" : "Reset password"}
      </button>

      <button type="button" className={styles.linkButton} onClick={onBack}>
        Back to log in
      </button>
    </form>
  );
}

export default function Auth() {
  const [tab, setTab] = useState("login");
  const [resetting, setResetting] = useState(false);

  if (getUserId()) return <Navigate to="/overview" replace />;

  return (
    <div className={styles.page}>
      <section className={styles.intro}>
        <Logo onDeep />
        <div className={styles.pitch}>
          <h1>Know where every rupee goes.</h1>
          <p>Set monthly budgets, log what you spend, and watch your savings goals fill up.</p>
        </div>
      </section>

      <main className={styles.panel}>
        <div className={styles.form}>
          {resetting ? (
            <ResetForm onBack={() => setResetting(false)} />
          ) : (
            <>
              <Segmented role="tablist" label="Account" options={TABS} value={tab} onChange={setTab} onPage />
              <AuthForm key={tab} mode={tab} onForgot={() => setResetting(true)} />
            </>
          )}
        </div>
      </main>
    </div>
  );
}
