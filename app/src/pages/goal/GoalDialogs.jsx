import ConfirmDelete from "../../components/ConfirmDelete";
import Field from "../../components/Field";
import FormModal from "../../components/FormModal";
import useSubmit from "../../hooks/useSubmit";
import ui from "../../components/ui.module.css";
import { createGoal, deleteGoal, editGoal } from "../../services/goal";
import { formatMoney } from "../../utils/format";
import { AMOUNT_INPUT, NAME_INPUT, TEXT_INPUT } from "../../utils/limits";

export function NewGoal({ onClose, onSaved }) {
  const { busy, error, submit } = useSubmit(
    (values) =>
      createGoal({
        goal_name: values.name.trim(),
        goal_description: values.description.trim() || null,
        goal_target_amount: Number(values.target),
      }),
    onSaved,
    "Couldn’t create the goal. Please try again."
  );

  return (
    <FormModal
      title="New goal"
      submitLabel="Create goal"
      busy={busy}
      error={error}
      onClose={onClose}
      onSubmit={submit}
    >
      <Field label="Goal name" name="name" {...NAME_INPUT} placeholder="e.g. Emergency fund" data-autofocus />
      <Field
        label="Description"
        optional
        name="description"
        {...TEXT_INPUT}
        placeholder="What you’re saving for"
      />
      <Field label="Target amount (₹)" name="target" {...AMOUNT_INPUT} placeholder="0" />
      <p className={ui.hint}>Each goal needs its own name.</p>
    </FormModal>
  );
}

export function EditGoal({ goal, onClose, onSaved }) {
  const { busy, error, submit } = useSubmit(
    (values) =>
      editGoal(goal.goal_id, {
        goal_name: values.name.trim(),
        // An empty string clears the description; the API ignores null.
        goal_description: values.description.trim(),
        goal_target_amount: Number(values.target),
        goal_current_amount: Number(values.saved),
      }),
    onSaved,
    "Couldn’t save the goal. Please try again."
  );

  return (
    <FormModal
      title="Edit goal"
      submitLabel="Save changes"
      busy={busy}
      error={error}
      onClose={onClose}
      onSubmit={submit}
    >
      <Field label="Goal name" name="name" {...NAME_INPUT} defaultValue={goal.goal_name} data-autofocus />
      <Field
        label="Description"
        optional
        name="description"
        {...TEXT_INPUT}
        defaultValue={goal.goal_description ?? ""}
      />
      <div className={ui.fieldRow}>
        <Field label="Target amount (₹)" name="target" {...AMOUNT_INPUT} defaultValue={goal.goal_target_amount} />
        <Field
          label="Saved so far (₹)"
          name="saved"
          {...AMOUNT_INPUT}
          min={0}
          defaultValue={goal.goal_current_amount}
        />
      </div>
    </FormModal>
  );
}

export function DeleteGoal({ goal, onClose, onSaved }) {
  const { busy, error, submit } = useSubmit(
    () => deleteGoal(goal.goal_id),
    onSaved,
    "Couldn’t delete the goal. Please try again."
  );

  return (
    <ConfirmDelete
      title={`Delete ${goal.goal_name}?`}
      text={`The ${formatMoney(goal.goal_current_amount)} saved toward it will stop being tracked. This can’t be undone.`}
      confirmLabel="Delete goal"
      busy={busy}
      error={error}
      onClose={onClose}
      onConfirm={submit}
    />
  );
}
