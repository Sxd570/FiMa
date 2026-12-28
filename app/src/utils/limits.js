/** Input rules matching what the API accepts, to spread onto a Field. */
const MAX_AMOUNT = 2147483647;

export const AMOUNT_INPUT = { type: "number", required: true, min: 1, max: MAX_AMOUNT, step: 1 };

export const TEXT_INPUT = { type: "text", maxLength: 255 };

/** Text that can't be blank or only spaces. */
export const NAME_INPUT = { ...TEXT_INPUT, required: true, pattern: ".*\\S.*", title: "Enter at least one character" };

export const EMAIL_INPUT = { type: "email", required: true, maxLength: 100 };

export const USER_NAME_MAX = 50;

/** The API hashes passwords with bcrypt, which takes up to 72 characters. */
export const NEW_PASSWORD_INPUT = { maxLength: 72 };
