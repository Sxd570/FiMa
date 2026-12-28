import { useEffect, useState } from "react";
import axios from "axios";
import { apiErrorMessage } from "../utils/apiError";

/**
 * Runs `load(key, signal)` when the page opens and whenever `key` changes.
 * `load` has to be the same function on every render. `reload` runs it again
 * and leaves the current data in place until the new data arrives.
 */
export default function useLoad(load, key, fallback) {
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState({});

  useEffect(() => {
    const controller = new AbortController();

    load(key, controller.signal)
      .then((data) => setState({ key, data }))
      .catch((e) => {
        if (!axios.isCancel(e)) setState({ key, error: apiErrorMessage(e, fallback) });
      });

    return () => controller.abort();
  }, [load, key, fallback, attempt]);

  // Data for another key, such as last month's budgets, is never shown under this one.
  const current = "key" in state && state.key === key ? state : {};
  return {
    data: current.data ?? null,
    error: current.error ?? null,
    reload: () => setAttempt((n) => n + 1),
  };
}
