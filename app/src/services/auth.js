import client from "./client";

/**
 * POST /login → { user_id }. 401 for a wrong password and 404 for an unknown email;
 * both get the same message, so the page doesn't reveal which emails have an account.
 */
export const loginService = async (email, password) => {
  try {
    const response = await client.post("/login", {
      user_email: email,
      password: password,
    });
    return response.data;
  } catch (error) {
    if ([401, 404].includes(error.response?.status)) error.userMessage = "Wrong email or password.";
    throw error;
  }
};

/** POST /signup → { user_id }. 409 with detail "User already exists" if the email is taken. */
export const signUpService = async (username, email, password) => {
  try {
    const response = await client.post("/signup", {
      user_name: username,
      user_email: email,
      password: password,
    });
    return response.data;
  } catch (error) {
    if (error.response?.status === 409) {
      error.userMessage = "An account with this email already exists. Log in instead.";
    }
    throw error;
  }
};

/**
 * POST /forgot-password → { user_id }. 404 when no account uses the email.
 * PoC: this resets the password for anyone who knows the email; ownership isn't verified.
 */
export const forgotPasswordService = async (email, password) => {
  try {
    const response = await client.post("/forgot-password", {
      user_email: email,
      password: password,
    });
    return response.data;
  } catch (error) {
    if (error.response?.status === 404) {
      error.userMessage = "No account found with this email.";
    }
    throw error;
  }
};
