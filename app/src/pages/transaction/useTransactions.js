import { useEffect, useState } from "react";
import axios from "axios";
import { getTransactions } from "../../services/transaction";
import { apiErrorMessage } from "../../utils/apiError";

const PAGE_SIZE = 20;

/** Loads transactions for the filters one page at a time, adding each page to the list. */
export default function useTransactions(filters) {
  // A new object restarts the request, so retrying the same page is `{ ...query }`.
  const [query, setQuery] = useState({ filters, page: 1 });
  const [result, setResult] = useState({ transactions: [], page: 1, hasMore: false });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Changed filters start again from the first page.
  if (query.filters !== filters) setQuery({ filters, page: 1 });

  useEffect(() => {
    const controller = new AbortController();
    const { from, to, budget, type } = query.filters;
    setLoading(true);
    setError(null);

    getTransactions(
      {
        page_number: query.page,
        page_size: PAGE_SIZE,
        from_date: from || undefined,
        to_date: to || undefined,
        budget_id: budget || undefined,
        transaction_type: type || undefined,
      },
      { signal: controller.signal }
    )
      .then((data) => {
        setResult((previous) => {
          const kept = query.page === 1 ? [] : previous.transactions;
          // The API doesn't order rows within a day, so a page can repeat a row.
          const seen = new Set(kept.map((t) => t.transaction_id));
          const added = data.transactions.filter((t) => !seen.has(t.transaction_id));
          return { transactions: [...kept, ...added], page: query.page, hasMore: data.has_more };
        });
        setLoading(false);
      })
      .catch((e) => {
        if (axios.isCancel(e)) return;
        // Rows from the previous filters would be misleading next to the new ones.
        if (query.page === 1) setResult({ transactions: [], page: 1, hasMore: false });
        setError(apiErrorMessage(e, "Couldn’t load transactions. Please try again."));
        setLoading(false);
      });

    return () => controller.abort();
  }, [query]);

  return {
    ...result,
    loading,
    loadingMore: loading && query.page > 1,
    error,
    loadMore: () => setQuery({ ...query, page: query.page + 1 }),
    retry: () => setQuery({ ...query }),
    reload: () => setQuery({ ...query, page: 1 }),
  };
}
