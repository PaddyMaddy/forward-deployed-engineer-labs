import { type Configuration, PublicClientApplication } from "@azure/msal-browser";

export const AUTH_MODE = (process.env.NEXT_PUBLIC_AUTH_MODE ?? "entra") as "entra" | "dev";
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export const API_SCOPES = [process.env.NEXT_PUBLIC_API_SCOPE ?? "api://knowledge-copilot/Copilot.Ask"];

// Single-page app registration in Entra ID: platform "Single-page application", redirect URI http://localhost:3000
export const msalConfig: Configuration = {
  auth: {
    clientId: process.env.NEXT_PUBLIC_ENTRA_CLIENT_ID ?? "",
    authority: `https://login.microsoftonline.com/${process.env.NEXT_PUBLIC_ENTRA_TENANT_ID ?? "organizations"}`,
    redirectUri: "/",
  },
  cache: { cacheLocation: "sessionStorage" },
};

let pca: PublicClientApplication | null = null;
export function msalInstance(): PublicClientApplication {
  if (!pca) pca = new PublicClientApplication(msalConfig);
  return pca;
}
