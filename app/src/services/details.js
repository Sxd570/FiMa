/**
 * The budget and goal lists only return ids and names, so this fetches each one's
 * details with `getOne`. One that was deleted in the meantime is left out.
 */
export async function getDetails(ids, getOne, signal) {
  const details = await Promise.all(
    ids.map((id) =>
      getOne(id, { signal }).catch((error) => {
        if (error.response?.status === 404) return null;
        throw error;
      })
    )
  );
  return details.filter(Boolean);
}
