import { useCallback, useEffect, useState } from "react";
import { Check, Plus } from "lucide-react";
import styles from "./Goal.module.css";
import ui from "../../components/ui.module.css";
import Modal from "../../components/Modal";
import { ErrorState, LoadingState } from "../../components/PageState";
import { ProgressBar } from "../../components/Progress";
import CategoryIcon from "../../utils/CategoryIcon";
import { useApp } from "../../store/appProvider";
import { addAmountToGoal, createGoal, deleteGoal, editGoal, getGoals, getGoalsOverview } from "../../services/goal";
import { apiErrorMessage } from "../../utils/apiError";
import { formatMoney } from "../../utils/format";

const QUICK_AMOUNTS = [1000, 5000, 10000];

/** Savings goals: create, edit, delete and record money saved toward each. */
export default function Goal() {
  const { user, refreshKey, showToast } = useApp();
  const [state, setState] = useState({ status: "loading", overview: null, goals: [], error: "" });
  // null, { mode: "new" }, { mode: "edit", goal } or { mode: "add", goal }
  const [modal, setModal] = useState(null);

  const load = useCallback(async () => {
    setState((s) => ({ ...s, status: s.overview ? "refreshing" : "loading", error: "" }));
    try {
      const [overview, list] = await Promise.all([getGoalsOverview(user.userId), getGoals(user.userId)]);
      const goals = [...(list.goal_details || [])].sort((a, b) => a.goal_name.localeCompare(b.goal_name));
      setState({ status: "ready", overview, goals, error: "" });
    } catch (err) {
      setState({ status: "error", overview: null, goals: [], error: apiErrorMessage(err, "Couldn't load your goals.") });
    }
  }, [user.userId]);

  useEffect(() => {
    load();
  }, [load, refreshKey]);

  const openNew = () => setModal({ mode: "new" });

  let content;
  if (state.status === "loading") {
    content = <LoadingState label="Loading goals…" />;
  } else if (state.status === "error") {
    content = <ErrorState message={state.error} onRetry={load} />;
  } else if (state.goals.length === 0) {
    content = (
      <div className={ui.stateDashed}>
        <span className={ui.stateTitle}>No goals yet</span>
        <span className={ui.stateText}>Pick something to save for, like a car or a trip.</span>
        <button type="button" className={ui.btnPrimary} onClick={openNew}>
          Create goal
        </button>
      </div>
    );
  } else {
    const { overview, goals } = state;
    const stillToSave = goals.reduce((sum, g) => sum + Math.max(0, g.goal_remaining_amount || 0), 0);
    content = (
      <>
        <section aria-label="Summary" className={`${ui.cardPadded} ${styles.summary}`}>
          <div className={styles.stat}>
            <span className={styles.statLabel}>Total saved</span>
            <span className={styles.statValue}>{formatMoney(overview.total_amount_saved)}</span>
          </div>
          <div className={`${styles.stat} ${styles.statDivided}`}>
            <span className={styles.statLabel}>Still to save</span>
            <span className={styles.statValue}>{formatMoney(stillToSave)}</span>
          </div>
          <div className={`${styles.stat} ${styles.statDivided}`}>
            <span className={styles.statLabel}>Goals reached</span>
            <span className={styles.statValue}>
              {overview.total_goals_completed} of {overview.total_goals_count}
            </span>
          </div>
        </section>

        <section aria-label="Your goals" className={styles.grid}>
          {goals.map((g) => {
            const pct = Math.round(g.goal_percentage || 0);
            const remaining = Math.max(0, g.goal_remaining_amount || 0);
            return (
              <article key={g.goal_id} className={`${ui.cardPadded} ${styles.goalCard}`}>
                <div className={styles.cardTop}>
                  <span className={ui.categoryIconLarge}>
                    <CategoryIcon name={g.goal_name} size={22} />
                  </span>
                  <div className={styles.cardTitleWrap}>
                    <h2 className={styles.cardTitle}>{g.goal_name}</h2>
                    {g.goal_description && <span className={styles.cardSub}>{g.goal_description}</span>}
                  </div>
                  {g.is_goal_reached && (
                    <span className={ui.badgeOk}>
                      <Check size={12} strokeWidth={2.8} aria-hidden="true" />
                      Reached
                    </span>
                  )}
                </div>

                <div className={styles.cardProgress}>
                  <div className={styles.cardAmounts}>
                    <span className={styles.cardSaved}>{formatMoney(g.goal_current_amount)}</span>
                    <span className={styles.cardOf}>
                      of {formatMoney(g.goal_target_amount)} · {pct}%
                    </span>
                  </div>
                  <ProgressBar large pct={pct} label={`${g.goal_name}: ${pct}% saved`} />
                </div>

                <div className={styles.cardFooter}>
                  <span className={styles.hint}>{g.is_goal_reached ? "Fully funded" : `${formatMoney(remaining)} to go`}</span>
                  <div className={styles.cardActions}>
                    <button
                      type="button"
                      className={`${ui.btnSecondary} ${ui.btnSmall}`}
                      aria-label={`Edit ${g.goal_name}`}
                      onClick={() => setModal({ mode: "edit", goal: g })}
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      className={`${ui.btnSecondary} ${ui.btnSmall}`}
                      aria-label={`Add money to ${g.goal_name}`}
                      onClick={() => setModal({ mode: "add", goal: g })}
                    >
                      Add money
                    </button>
                  </div>
                </div>
              </article>
            );
          })}
        </section>
      </>
    );
  }

  return (
    <div className={ui.page}>
      <div className={ui.pageHeader}>
        <div className={ui.pageHeading}>
          <h1 className={ui.pageTitle}>Goals</h1>
          <p className={ui.pageSubtitle}>Put money aside for the things that matter.</p>
        </div>
        <button type="button" className={ui.btnPrimary} onClick={openNew}>
          <Plus size={18} strokeWidth={2.2} aria-hidden="true" />
          Create goal
        </button>
      </div>

      {content}

      {modal?.mode === "add" && (
        <AddMoneyDialog
          key={`add-${modal.goal.goal_id}`}
          goal={modal.goal}
          userId={user.userId}
          onClose={() => setModal(null)}
          onDone={(message) => {
            setModal(null);
            showToast(message);
            load();
          }}
        />
      )}
      {(modal?.mode === "new" || modal?.mode === "edit") && (
        <GoalDialog
          key={modal.mode === "edit" ? `edit-${modal.goal.goal_id}` : "new"}
          goal={modal.goal}
          userId={user.userId}
          onClose={() => setModal(null)}
          onDone={(message) => {
            setModal(null);
            showToast(message);
            load();
          }}
        />
      )}
    </div>
  );
}

function GoalDialog({ goal, userId, onClose, onDone }) {
  const isEdit = !!goal;
  const [name, setName] = useState(isEdit ? goal.goal_name : "");
  const [description, setDescription] = useState(isEdit ? goal.goal_description || "" : "");
  const [target, setTarget] = useState(isEdit ? String(goal.goal_target_amount) : "");
  const [saved, setSaved] = useState(isEdit ? String(goal.goal_current_amount) : "");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const targetValue = parseFloat(target);
  const savedValue = saved.trim() === "" ? 0 : parseFloat(saved);
  let planNote = "Pick a target amount to see how far you have to go.";
  if (targetValue > 0) {
    const toGo = targetValue - (isEdit ? savedValue || 0 : 0);
    planNote = toGo <= 0 ? "This goal will be fully funded." : `${formatMoney(toGo)} still to save.`;
  }

  const save = async (e) => {
    e.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) return setError("Give the goal a name.");
    if (!(targetValue > 0)) return setError("Enter a target amount greater than ₹0.");
    if (isEdit && (isNaN(savedValue) || savedValue < 0)) return setError("Saved so far can't be less than ₹0.");
    // The API skips a saved amount of 0, so it can't reset a goal to nothing saved.
    if (isEdit && savedValue === 0 && goal.goal_current_amount > 0) {
      return setError("Saved so far can't be set back to ₹0. Enter the amount you have saved.");
    }

    setBusy(true);
    setError("");
    try {
      if (isEdit) {
        await editGoal(userId, {
          goal_id: goal.goal_id,
          goal_name: trimmed,
          goal_description: description.trim(),
          goal_target_amount: targetValue,
          goal_current_amount: savedValue,
        });
        onDone("Goal saved");
      } else {
        const result = await createGoal(userId, {
          goal_name: trimmed,
          goal_description: description.trim(),
          goal_target_amount: targetValue,
        });
        // A duplicate name comes back as a 200 with this status rather than an error.
        if (result?.status && result.status !== "success") {
          setError(`You already have a goal called ${trimmed}.`);
          setBusy(false);
          return;
        }
        onDone("Goal created");
      }
    } catch (err) {
      setError(apiErrorMessage(err, isEdit ? "Couldn't save the goal. Please try again." : "Couldn't create the goal. Please try again."));
      setBusy(false);
    }
  };

  const remove = async () => {
    setBusy(true);
    setError("");
    try {
      await deleteGoal(userId, goal.goal_id);
      onDone(`${goal.goal_name} deleted`);
    } catch (err) {
      setError(apiErrorMessage(err, `Couldn't delete ${goal.goal_name}. Please try again.`));
      setBusy(false);
    }
  };

  return (
    <Modal title={isEdit ? "Edit goal" : "Create goal"} onClose={onClose}>
      <form className={ui.form} onSubmit={save} noValidate>
        <div className={ui.dialogBody}>
          <div className={ui.field}>
            <label htmlFor="goal-name" className={ui.label}>
              Goal name
            </label>
            <input
              id="goal-name"
              type="text"
              maxLength={100}
              placeholder="e.g. New laptop"
              className={ui.input}
              value={name}
              onChange={(e) => {
                setName(e.target.value);
                setError("");
              }}
            />
          </div>

          <div className={ui.field}>
            <label htmlFor="goal-desc" className={ui.label}>
              Description <span className={styles.optional}>(optional)</span>
            </label>
            <input
              id="goal-desc"
              type="text"
              maxLength={255}
              placeholder="What it's for"
              className={ui.input}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
          </div>

          <div className={isEdit ? ui.fieldRow : undefined}>
            <div className={ui.field}>
              <label htmlFor="goal-target" className={ui.label}>
                Target amount
              </label>
              {isEdit ? (
                <input
                  id="goal-target"
                  type="number"
                  inputMode="decimal"
                  min="0"
                  step="any"
                  placeholder="0"
                  className={`${ui.input} tabular`}
                  value={target}
                  onChange={(e) => {
                    setTarget(e.target.value);
                    setError("");
                  }}
                />
              ) : (
                <div className={ui.moneyField}>
                  <span aria-hidden="true" className={ui.moneySymbol}>
                    ₹
                  </span>
                  <input
                    id="goal-target"
                    type="number"
                    inputMode="decimal"
                    min="0"
                    step="any"
                    placeholder="0"
                    className={ui.moneyInput}
                    value={target}
                    onChange={(e) => {
                      setTarget(e.target.value);
                      setError("");
                    }}
                  />
                </div>
              )}
            </div>
            {isEdit && (
              <div className={ui.field}>
                <label htmlFor="goal-saved" className={ui.label}>
                  Saved so far (₹)
                </label>
                <input
                  id="goal-saved"
                  type="number"
                  inputMode="decimal"
                  min="0"
                  step="any"
                  placeholder="0"
                  className={`${ui.input} tabular`}
                  value={saved}
                  onChange={(e) => {
                    setSaved(e.target.value);
                    setError("");
                  }}
                />
              </div>
            )}
          </div>

          <p className={ui.hint}>{planNote}</p>

          {error && (
            <p role="alert" className={ui.formError}>
              {error}
            </p>
          )}
        </div>

        <div className={ui.dialogFooter}>
          {isEdit && (
            <button type="button" className={ui.btnDanger} onClick={remove} disabled={busy}>
              Delete goal
            </button>
          )}
          <div className={ui.dialogFooterEnd}>
            <button type="button" className={ui.btnSecondary} onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className={ui.btnPrimary} disabled={busy}>
              {busy ? "Saving…" : isEdit ? "Save changes" : "Create goal"}
            </button>
          </div>
        </div>
      </form>
    </Modal>
  );
}

function AddMoneyDialog({ goal, userId, onClose, onDone }) {
  const [amount, setAmount] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const remaining = Math.max(0, Math.round(goal.goal_remaining_amount || 0));

  const save = async (e) => {
    e.preventDefault();
    const value = Math.round(parseFloat(amount));
    // The API takes whole rupees.
    if (!(value >= 1)) return setError("Enter an amount of at least ₹1.");

    setBusy(true);
    setError("");
    try {
      await addAmountToGoal(userId, goal.goal_id, value);
      onDone(`${formatMoney(value)} added to ${goal.goal_name}`);
    } catch (err) {
      setError(apiErrorMessage(err, "Couldn't add the money. Please try again."));
      setBusy(false);
    }
  };

  const pick = (value) => {
    setAmount(String(value));
    setError("");
  };

  return (
    <Modal title={`Add money to ${goal.goal_name}`} onClose={onClose}>
      <form className={ui.form} onSubmit={save} noValidate>
        <div className={ui.dialogBody}>
          <div className={ui.field}>
            <label htmlFor="goal-amt" className={ui.label}>
              Amount
            </label>
            <div className={ui.moneyField}>
              <span aria-hidden="true" className={ui.moneySymbol}>
                ₹
              </span>
              <input
                id="goal-amt"
                type="number"
                inputMode="numeric"
                min="1"
                step="1"
                placeholder="0"
                className={ui.moneyInput}
                value={amount}
                onChange={(e) => {
                  setAmount(e.target.value);
                  setError("");
                }}
              />
            </div>
          </div>

          <div className={styles.quick}>
            {QUICK_AMOUNTS.map((v) => (
              <button key={v} type="button" className={ui.chip} onClick={() => pick(v)}>
                {formatMoney(v)}
              </button>
            ))}
            {remaining > 0 && (
              <button type="button" className={ui.chip} onClick={() => pick(remaining)}>
                Remaining · {formatMoney(remaining)}
              </button>
            )}
          </div>

          <p className={ui.hint}>
            {formatMoney(goal.goal_current_amount)} saved of {formatMoney(goal.goal_target_amount)}. This records the
            money in FiMa; it doesn't move any money.
          </p>

          {error && (
            <p role="alert" className={ui.formError}>
              {error}
            </p>
          )}
        </div>

        <div className={ui.dialogFooter}>
          <div className={ui.dialogFooterEnd}>
            <button type="button" className={ui.btnSecondary} onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className={ui.btnPrimary} disabled={busy}>
              {busy ? "Saving…" : "Add money"}
            </button>
          </div>
        </div>
      </form>
    </Modal>
  );
}
