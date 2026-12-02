import client from "./client";

/** POST /login → { user_id }. 401 with detail "Invalid credentials" on a wrong email or password. */
export const loginService = async (email, password) => {
  const response = await client.post("/login", {
    user_email: email,
    password: password,
  });
  return response.data;
};

/** POST /signup → { user_id }. 409 with detail "User already exists" if the email is taken. */
export const signUpService = async (username, email, password) => {
  const response = await client.post("/signup", {
    user_name: username,
    user_email: email,
    password: password,
  });
  return response.data;
};
