import { useState } from "react";
import Alert from "../../components/Alert";
import Chip from "../../components/Chip";
import Field from "../../components/Field";
import Icon from "../../components/Icon";
import LoadError from "../../components/LoadError";
import Menu from "../../components/Menu";
import Notice from "../../components/Notice";
import PageHeader from "../../components/PageHeader";
import ProgressBar from "../../components/ProgressBar";
import Segmented from "../../components/Segmented";
import Select from "../../components/Select";
import useLoad from "../../hooks/useLoad";
import useSubmit from "../../hooks/useSubmit";
import { DeleteGoal, EditGoal, NewGoal } from "./GoalDialogs";
import ui from "../../components/ui.module.css";
import styles from "./Goal.module.css";
import { getDetails } from "../../services/details";
import { addMoneyToGoal, getGoal, getGoals, getGoalsOverview } from "../../services/goal";
import { formatMoney, percentOf, shortMonth } from "../../utils/format";
import { GOAL_SORTS, goalPercent, isOverdue, monthsLeft, savePerMonth } from "../../utils/goal";
import { AMOUNT_INPUT } from "../../utils/limits";

const RING_RADIUS = 32;
const RING_LENGTH = 2 * Math.PI * RING_RADIUS;

const SORT_OPTIONS = Object.entries(GOAL_SORTS).map(([value, { label }]) => ({ value, label }));

const EMPTY = {
  pending: { title: "Nothing pending", text: "Every goal has reached its target." },
  done: { title: "No completed goals yet", text: "Goals move here once they reach their target." },
};

async function loadGoals(_key, signal) {
  const [overview, list] = await Promise.all([getGoalsOverview({ signal }), getGoals({ signal })]);
  const ids = list.goals.map((g) => g.goal_id);
  return { overview, goals: await getDetails(ids, getGoal, signal) };
}

function Summary({ overview }) {
  const saved = overview.total_amount_saved;
  const target = overview.total_goal_amount;

  return (
    <section aria-label="Goals summary" className={styles.summary}>
      <div className={styles.saved}>
        <span className={styles.summaryLabel}>Saved across all goals</span>
        <div className={styles.savedAmount}>
          <strong>{formatMoney(saved)}</strong>
          <span>of {formatMoney(target)}</span>
        </div>
        <ProgressBar percent={percentOf(saved, target)} tone="light" />
      </div>
      <div className={styles.counts}>
        <div>
          <strong>{overview.total_goals_count}</strong>
          <span className={styles.summaryLabel}>Goals</span>
        </div>
        <div>
          <strong>{overview.total_goals_completed}</strong>
          <span className={styles.summaryLabel}>Reached</span>
        </div>
      </div>
    </section>
  );
}

/** "May 2027 · save ₹27,500 a month" */
function dueText(goal) {
  if (!goal.goal_target_date) return "No target month";
  const month = shortMonth(goal.goal_target_date);
  const months = monthsLeft(goal);
  if (goal.is_goal_reached) return `Target was ${month}`;
  if (months < 0) return `Was due ${month} · ${-months} ${months === -1 ? "month" : "months"} ago`;
  if (months === 0) return "Due this month";
  return `${month} · save ${savePerMonth(goal.goal_remaining_amount, months)} a month`;
}

function Ring({ percent, overdue }) {
  return (
    <div className={styles.ring}>
      <svg width="76" height="76" viewBox="0 0 76 76" aria-hidden="true">
        <circle cx="38" cy="38" r={RING_RADIUS} className={styles.ringTrack} />
        {percent > 0 && (
          <circle
            cx="38"
            cy="38"
            r={RING_RADIUS}
            className={overdue ? `${styles.ringFill} ${styles.ringOverdue}` : styles.ringFill}
            strokeDasharray={`${(RING_LENGTH * Math.min(percent, 100)) / 100} ${RING_LENGTH}`}
            transform="rotate(-90 38 38)"
          />
        )}
      </svg>
      <span>{percent}%</span>
    </div>
  );
}

function AddMoney({ goal, onClose, onSaved }) {
  const { busy, error, submit } = useSubmit(
    (amount) => addMoneyToGoal(goal.goal_id, amount),
    onSaved,
    "Couldn’t add the money. Please try again."
  );

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!busy) submit(Number(new FormData(e.currentTarget).get("amount")));
  };

  return (
    <form className={styles.addForm} onSubmit={handleSubmit}>
      <Field label="Amount to add (₹)" name="amount" {...AMOUNT_INPUT} placeholder="0" autoFocus />
      <button type="submit" className={ui.button} disabled={busy}>
        {busy ? "Adding…" : "Add"}
      </button>
      <button type="button" className={ui.buttonSecondary} onClick={onClose}>
        Cancel
      </button>
      {error && <Alert>{error}</Alert>}
    </form>
  );
}

function GoalCard({ goal, adding, onAdd, onCloseAdd, onAdded, onEdit, onDelete }) {
  const overdue = isOverdue(goal);

  return (
    <article className={`${ui.card} ${styles.goal}`}>
      <div className={styles.goalTop}>
        <Ring percent={goalPercent(goal)} overdue={overdue} />
        <div className={styles.goalText}>
          <div className={styles.goalName}>
            <h3>{goal.goal_name}</h3>
            {overdue && <Chip tone="warn">Overdue</Chip>}
            {goal.is_goal_reached && (
              <Chip tone="ok">
                <Icon name="check" size={12} strokeWidth={3} />
                Reached
              </Chip>
            )}
          </div>
          <p>{goal.goal_description}</p>
        </div>
        <Menu
          label={`More actions for ${goal.goal_name}`}
          icon="more"
          className={`${ui.cardMenu} ${styles.menu}`}
          buttonClassName={ui.cardMenuButton}
          items={[
            { label: "Edit goal", icon: "edit", onSelect: onEdit },
            { label: "Delete", icon: "trash", danger: true, onSelect: onDelete },
          ]}
        />
      </div>
      <div className={styles.amounts}>
        <span>
          <strong>{formatMoney(goal.goal_current_amount)}</strong> of {formatMoney(goal.goal_target_amount)}
        </span>
        <span className={styles.remaining}>
          {goal.is_goal_reached ? "Done" : `${formatMoney(goal.goal_remaining_amount)} to go`}
        </span>
      </div>
      <div className={styles.due}>
        <Icon name="calendar" size={16} />
        <span className={overdue ? styles.overdue : undefined}>{dueText(goal)}</span>
      </div>
      {adding && <AddMoney goal={goal} onClose={onCloseAdd} onSaved={onAdded} />}
      {!adding && !goal.is_goal_reached && (
        <div className={styles.addRow}>
          <button type="button" className={`${ui.button} ${styles.addButton}`} onClick={onAdd}>
            <Icon name="plus" size={16} strokeWidth={2.2} />
            Add money
          </button>
        </div>
      )}
    </article>
  );
}

export default function Goal() {
  const [tab, setTab] = useState("pending");
  const [sort, setSort] = useState("closest");
  const [addingTo, setAddingTo] = useState(null);
  // { type: "new" | "edit" | "delete", goal }
  const [dialog, setDialog] = useState(null);

  const { data, error, reload } = useLoad(loadGoals, "goals", "Couldn’t load goals. Please try again.");
  const goals = data?.goals ?? [];
  const lists = {
    pending: goals.filter((g) => !g.is_goal_reached).sort(GOAL_SORTS[sort].compare()),
    done: goals.filter((g) => g.is_goal_reached),
  };
  const visible = lists[tab];
  const closeDialog = () => setDialog(null);
  const handleSaved = () => {
    closeDialog();
    setAddingTo(null);
    reload();
  };
  const dialogProps = { onClose: closeDialog, onSaved: handleSaved };

  const tabOption = (value, label) => ({
    value,
    label: (
      <>
        {label} <span className={styles.count}>{lists[value].length}</span>
      </>
    ),
  });

  const handleTab = (next) => {
    setTab(next);
    setAddingTo(null);
  };

  return (
    <>
      <PageHeader title="Savings goals" subtitle="Put money aside for the things that matter.">
        <button type="button" className={`${ui.button} ${ui.buttonLarge}`} onClick={() => setDialog({ type: "new" })}>
          <Icon name="plus" strokeWidth={2.2} />
          New goal
        </button>
      </PageHeader>

      {error && <LoadError message={error} onRetry={reload} />}
      {!error && !data && <Notice>Loading goals…</Notice>}
      {data && goals.length === 0 && (
        <Notice title="No goals yet">Create one and add money to it as you save.</Notice>
      )}
      {goals.length > 0 && (
        <>
          <Summary overview={data.overview} />

          <div className={styles.listHeader}>
            <Segmented
              role="tablist"
              label="Goal status"
              options={[tabOption("pending", "Pending"), tabOption("done", "Done")]}
              value={tab}
              onChange={handleTab}
              onPage
              className={styles.tabs}
            />
            {tab === "pending" && <Select label="Sort by" options={SORT_OPTIONS} value={sort} onChange={setSort} />}
          </div>

          {visible.length === 0 && (
            <Notice title={EMPTY[tab].title}>{EMPTY[tab].text}</Notice>
          )}

          <section key={`${tab} ${sort}`} aria-label="Goals" className={`${styles.grid} ${ui.scrollArea}`}>
            {visible.map((goal) => (
              <GoalCard
                key={goal.goal_id}
                goal={goal}
                adding={addingTo === goal.goal_id}
                onAdd={() => setAddingTo(goal.goal_id)}
                onCloseAdd={() => setAddingTo(null)}
                onAdded={handleSaved}
                onEdit={() => setDialog({ type: "edit", goal })}
                onDelete={() => setDialog({ type: "delete", goal })}
              />
            ))}
          </section>
        </>
      )}

      {dialog?.type === "new" && <NewGoal {...dialogProps} />}
      {dialog?.type === "edit" && <EditGoal goal={dialog.goal} {...dialogProps} />}
      {dialog?.type === "delete" && <DeleteGoal goal={dialog.goal} {...dialogProps} />}
    </>
  );
}
