import ConfirmDelete from "../../components/ConfirmDelete";
import Field from "../../components/Field";
import FormModal from "../../components/FormModal";
import useSubmit from "../../hooks/useSubmit";
import ui from "../../components/ui.module.css";
import styles from "./Budget.module.css";
import { createBudget, deleteBudget, editBudgetLimit } from "../../services/budget";
import { formatMoney, monthLabel } from "../../utils/format";
import { AMOUNT_INPUT, NAME_INPUT, TEXT_INPUT } from "../../utils/limits";

export function NewBudget({ month, onClose, onSaved }) {
  const { busy, error, submit } = useSubmit(
    (values) =>
      createBudget({
        budget_name: values.name.trim(),
        budget_month: month,
        budget_limit: Number(values.limit),
        description: values.note.trim() || null,
      }),
    onSaved,
    "Couldn’t create the budget. Please try again."
  );

  return (
    <FormModal
      title="New budget"
      subtitle={`For ${monthLabel(month)}`}
      submitLabel="Create budget"
      busy={busy}
      error={error}
      onClose={onClose}
      onSubmit={submit}
    >
      <Field label="Category name" name="name" {...NAME_INPUT} placeholder="e.g. Rent" data-autofocus />
      <Field label="Monthly limit (₹)" name="limit" {...AMOUNT_INPUT} placeholder="0" />
      <Field label="Note" optional name="note" {...TEXT_INPUT} placeholder="What this covers" />
      <p className={ui.hint}>The name can’t be changed later, only the limit.</p>
    </FormModal>
  );
}

export function EditLimit({ budget, month, onClose, onSaved }) {
  const { busy, error, submit } = useSubmit(
    (values) => editBudgetLimit(budget.budget_id, Number(values.limit)),
    onSaved,
    "Couldn’t save the limit. Please try again."
  );

  return (
    <FormModal
      title="Edit limit"
      subtitle={`${budget.budget_name} · ${monthLabel(month)}`}
      submitLabel="Save limit"
      busy={busy}
      error={error}
      onClose={onClose}
      onSubmit={submit}
    >
      <Field
        label="New monthly limit (₹)"
        hint={`${formatMoney(budget.budget_spent_amount)} spent so far this month`}
        name="limit"
        {...AMOUNT_INPUT}
        defaultValue={budget.budget_allocated_amount}
        data-autofocus
        controlClassName={styles.limitInput}
      />
    </FormModal>
  );
}

export function DeleteBudget({ budget, month, onClose, onSaved }) {
  const { busy, error, submit } = useSubmit(
    () => deleteBudget(budget.budget_id),
    onSaved,
    "Couldn’t delete the budget. Please try again."
  );

  return (
    <ConfirmDelete
      title={`Delete the ${budget.budget_name} budget?`}
      text={`This removes the budget for ${monthLabel(month)}. It can’t be undone.`}
      confirmLabel="Delete budget"
      busy={busy}
      error={error}
      onClose={onClose}
      onConfirm={submit}
    />
  );
}
