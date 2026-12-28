import axios from "axios";
import { API_BASE_URL, API_VERSION } from "../env";
import { getUserId } from "../utils/session";

/** Shared axios instance for the FiMa API (api/api, /api/v1). */
const client = axios.create({
  baseURL: `${API_BASE_URL}${API_VERSION}`,
  headers: { "Content-Type": "application/json" },
});

// Read on every request, so it follows logging in and out.
client.interceptors.request.use((config) => {
  const userId = getUserId();
  if (userId) config.headers.set("X-User-ID", userId);
  return config;
});

export default client;
