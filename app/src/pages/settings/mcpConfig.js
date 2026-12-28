import { MCP_URL } from "../../env";

/**
 * MCP client config for the logged-in user, as pretty JSON to paste into an AI app.
 * The user id rides in the X-User-ID header, the same identity header the rest of the API uses.
 */
export function buildMcpConfig(userId) {
  const config = {
    mcpServers: {
      fima: {
        url: MCP_URL,
        headers: {
          "X-User-ID": userId,
        },
      },
    },
  };
  return JSON.stringify(config, null, 2);
}
