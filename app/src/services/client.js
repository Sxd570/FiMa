import axios from "axios";
import { API_BASE_URL, API_VERSION } from "../env";

/** Shared axios instance for the FiMa API (api/api, /api/v1). */
const client = axios.create({
  baseURL: `${API_BASE_URL}${API_VERSION}`,
  headers: { "Content-Type": "application/json" },
});

export default client;
