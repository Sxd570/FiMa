import { useEffect, useState } from "react";
import axios from "axios";
import { getBudgets } from "../../services/budget";

/**
 * Budgets of one or more months, as [{ budget_id, budget_name, month }].
 * `months` is "YYYY-MM" values joined with commas, so it can be compared between renders.
 */
export default function useBudgets(months) {
  const [state, setState] = useState({ months: null, budgets: [], failed: false });

  useEffect(() => {
    if (!months) return undefined;
    const controller = new AbortController();

    Promise.all(
      months.split(",").map(async (month) => {
        const data = await getBudgets(month, { signal: controller.signal });
        return data.budgets.map((b) => ({ ...b, month }));
      })
    )
      .then((lists) => setState({ months, budgets: lists.flat(), failed: false }))
      .catch((e) => {
        if (!axios.isCancel(e)) setState({ months, budgets: [], failed: true });
      });

    return () => controller.abort();
  }, [months]);

  const loading = Boolean(months) && state.months !== months;
  return {
    budgets: loading || !months ? [] : state.budgets,
    loading,
    failed: !loading && state.failed,
  };
}
