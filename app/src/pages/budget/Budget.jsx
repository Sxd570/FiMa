import { useId, useState } from "react";
import Chip from "../../components/Chip";
import Icon from "../../components/Icon";
import LoadError from "../../components/LoadError";
import Menu from "../../components/Menu";
import MonthPicker from "../../components/MonthPicker";
import Notice from "../../components/Notice";
import PageHeader from "../../components/PageHeader";
import ProgressBar from "../../components/ProgressBar";
import useLoad from "../../hooks/useLoad";
import { DeleteBudget, EditLimit, NewBudget } from "./BudgetDialogs";
import ui from "../../components/ui.module.css";
import styles from "./Budget.module.css";
import { getBudget, getBudgetOverview, getBudgets } from "../../services/budget";
import { getDetails } from "../../services/details";
import { budgetState, percentText, remainingText } from "../../utils/budget";
import { formatMoney, monthLabel, todayISO } from "../../utils/format";

const STATE_LABEL = { over: "Over limit", warn: "Near limit", ok: "On track" };

const SORTS = {
  used: { label: "Most used first", compare: (a, b) => b.budget_percentage_spent - a.budget_percentage_spent },
  name: { label: "Name", compare: (a, b) => a.budget_name.localeCompare(b.budget_name) },
  limit: { label: "Largest limit", compare: (a, b) => b.budget_allocated_amount - a.budget_allocated_amount },
};

async function loadMonth(month, signal) {
  const [overview, list] = await Promise.all([getBudgetOverview(month, { signal }), getBudgets(month, { signal })]);
  const ids = list.budgets.map((b) => b.budget_id);
  return { overview, budgets: await getDetails(ids, getBudget, signal) };
}

function Summary({ overview }) {
  const remaining = overview.budget_remaining_amount;
  const over = overview.budget_over_limit_count;
  const near = overview.budget_near_limit_count;

  return (
    <section aria-label="Month summary" className={`${ui.card} ${styles.summary}`}>
      <div>
        <span>Total budget</span>
        <strong>{formatMoney(overview.budget_total_budget)}</strong>
      </div>
      <div>
        <span>Spent</span>
        <strong>
          {formatMoney(overview.budget_total_spent)}{" "}
          <small>· {percentText(overview.budget_percentage_spent)}</small>
        </strong>
      </div>
      <div>
        <span>Remaining</span>
        <strong className={remaining < 0 ? styles.negative : styles.positive}>{formatMoney(remaining)}</strong>
      </div>
      <div>
        <span>Alerts</span>
        <div className={styles.alerts}>
          {over > 0 && <Chip tone="over">{over} over</Chip>}
          {near > 0 && <Chip tone="warn">{near} near limit</Chip>}
          {!over && !near && <Chip tone="ok">All on track</Chip>}
        </div>
      </div>
    </section>
  );
}

function BudgetCard({ budget, onEdit, onDelete }) {
  const state = budgetState(budget);
  const percent = budget.budget_percentage_spent;

  return (
    <article className={`${ui.card} ${styles.budget}`}>
      <div className={styles.budgetTop}>
        <h3>{budget.budget_name}</h3>
        <Chip tone={state}>{STATE_LABEL[state]}</Chip>
        <Menu
          label={`More actions for ${budget.budget_name}`}
          icon="more"
          className={ui.cardMenu}
          buttonClassName={ui.cardMenuButton}
          items={[
            { label: "Edit limit", icon: "edit", onSelect: onEdit },
            { label: "Delete", icon: "trash", danger: true, onSelect: onDelete },
          ]}
        />
      </div>
      <div className={styles.spent}>
        <strong>{formatMoney(budget.budget_spent_amount)}</strong>
        <span>of {formatMoney(budget.budget_allocated_amount)}</span>
      </div>
      <ProgressBar percent={percent ?? 100} tone={state} />
      <div className={styles.budgetBottom}>
        <span data-state={state} className={styles.remaining}>
          {remainingText(budget)}
        </span>
        <span className={styles.percent}>{percentText(percent)}</span>
      </div>
    </article>
  );
}

export default function Budget() {
  const [month, setMonth] = useState(() => todayISO().slice(0, 7));
  const [sort, setSort] = useState("used");
  // { type: "new" | "edit" | "delete", budget }
  const [dialog, setDialog] = useState(null);
  const sortId = useId();

  const { data, error, reload } = useLoad(loadMonth, month, "Couldn’t load budgets. Please try again.");
  const sorted = data ? [...data.budgets].sort(SORTS[sort].compare) : [];
  const closeDialog = () => setDialog(null);
  const handleSaved = () => {
    closeDialog();
    reload();
  };
  const dialogProps = { month, onClose: closeDialog, onSaved: handleSaved };

  return (
    <>
      <PageHeader title="Budgets" subtitle="Monthly limits per spending category.">
        <MonthPicker month={month} onChange={setMonth} />
        <button type="button" className={`${ui.button} ${ui.buttonLarge}`} onClick={() => setDialog({ type: "new" })}>
          <Icon name="plus" strokeWidth={2.2} />
          New budget
        </button>
      </PageHeader>

      {error && <LoadError message={error} onRetry={reload} />}
      {!error && !data && <Notice>Loading budgets…</Notice>}
      {data && sorted.length === 0 && (
        <Notice title={`No budgets for ${monthLabel(month)}`}>Create one to start tracking what you spend.</Notice>
      )}
      {sorted.length > 0 && (
        <>
          <Summary overview={data.overview} />

          <div className={styles.listHeader}>
            <h2 className={ui.sectionTitle}>
              {sorted.length} {sorted.length === 1 ? "budget" : "budgets"}
            </h2>
            <div className={styles.sort}>
              <label htmlFor={sortId}>Sort by</label>
              <select id={sortId} className={ui.input} value={sort} onChange={(e) => setSort(e.target.value)}>
                {Object.entries(SORTS).map(([value, { label }]) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <section key={`${month} ${sort}`} aria-label="Budgets" className={`${styles.grid} ${ui.scrollArea}`}>
            {sorted.map((budget) => (
              <BudgetCard
                key={budget.budget_id}
                budget={budget}
                onEdit={() => setDialog({ type: "edit", budget })}
                onDelete={() => setDialog({ type: "delete", budget })}
              />
            ))}
          </section>
        </>
      )}

      {dialog?.type === "new" && <NewBudget {...dialogProps} />}
      {dialog?.type === "edit" && <EditLimit budget={dialog.budget} {...dialogProps} />}
      {dialog?.type === "delete" && <DeleteBudget budget={dialog.budget} {...dialogProps} />}
    </>
  );
}
