/**
 * Turn an axios error into a message that is safe to show.
 *
 * The API returns `detail` for errors it raises on purpose (401, 404, 409).
 * Everything else comes back as a 500 with a raw database message, which
 * isn't useful to a person, so those fall back to `fallback`.
 */
export function apiErrorMessage(error, fallback = "Something went wrong. Please try again.") {
  // Set by a service when the API reports a problem without an error status.
  if (error?.userMessage) return error.userMessage;
  if (!error?.response) {
    return "Can't reach the server. Check that the API is running and try again.";
  }
  const detail = error.response.data?.detail;
  if (typeof detail === "string" && error.response.status < 500) {
    return detail;
  }
  return fallback;
}
