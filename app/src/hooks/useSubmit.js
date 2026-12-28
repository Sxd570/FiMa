import { useState } from "react";
import { apiErrorMessage } from "../utils/apiError";

/** Runs `action`, then `onDone` if it worked. If it failed, `error` says why. */
export default function useSubmit(action, onDone, fallback) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  const submit = async (values) => {
    setBusy(true);
    setError(null);
    try {
      await action(values);
    } catch (e) {
      setError(apiErrorMessage(e, fallback));
      setBusy(false);
      return;
    }
    onDone();
  };

  return { busy, error, submit };
}
