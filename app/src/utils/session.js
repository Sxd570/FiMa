const USER_KEY = "fima.userId";

/** Id of the logged-in user, or null. The API has no token: it identifies the user by this id. */
export function getUserId() {
  return localStorage.getItem(USER_KEY);
}

export function startSession(userId) {
  localStorage.setItem(USER_KEY, userId);
}

export function endSession() {
  localStorage.removeItem(USER_KEY);
}
