import { useState } from "react";
import ConfirmDelete from "../../components/ConfirmDelete";
import Field from "../../components/Field";
import FormModal from "../../components/FormModal";
import useSubmit from "../../hooks/useSubmit";
import TargetMonth from "./TargetMonth";
import ui from "../../components/ui.module.css";
import { createGoal, deleteGoal, editGoal } from "../../services/goal";
import { formatMoney } from "../../utils/format";
import { AMOUNT_INPUT, NAME_INPUT, TEXT_INPUT } from "../../utils/limits";

export function NewGoal({ onClose, onSaved }) {
  const [target, setTarget] = useState("");
  const { busy, error, submit } = useSubmit(
    (values) =>
      createGoal({
        goal_name: values.name.trim(),
        goal_description: values.description.trim() || null,
        goal_target_amount: Number(values.target),
        goal_target_date: values.targetMonth || null,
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
      <Field
        label="Target amount (₹)"
        name="target"
        {...AMOUNT_INPUT}
        placeholder="0"
        value={target}
        onChange={(e) => setTarget(e.target.value)}
      />
      <TargetMonth target={target} />
      <p className={ui.hint}>Each goal needs its own name.</p>
    </FormModal>
  );
}

export function EditGoal({ goal, onClose, onSaved }) {
  const [target, setTarget] = useState(goal.goal_target_amount);
  const [saved, setSaved] = useState(goal.goal_current_amount);
  const targetMonth = goal.goal_target_date ?? "";

  const { busy, error, submit } = useSubmit(
    (values) =>
      editGoal(goal.goal_id, {
        goal_name: values.name.trim(),
        // An empty string clears the description; the API ignores null.
        goal_description: values.description.trim(),
        goal_target_amount: Number(values.target),
        goal_current_amount: Number(values.saved),
        // Left out when it is the same: the API keeps the current month.
        goal_target_date: values.targetMonth === targetMonth ? undefined : values.targetMonth,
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
        <Field
          label="Target amount (₹)"
          name="target"
          {...AMOUNT_INPUT}
          value={target}
          onChange={(e) => setTarget(e.target.value)}
        />
        <Field
          label="Saved so far (₹)"
          name="saved"
          {...AMOUNT_INPUT}
          min={0}
          value={saved}
          onChange={(e) => setSaved(e.target.value)}
        />
      </div>
      <TargetMonth initial={targetMonth} target={target} saved={saved} />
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
