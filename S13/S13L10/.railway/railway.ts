// Railway Infrastructure as Code (replaces railway.json "Config as Code", which works for legacy services until 2027-01-01).
// Preview: `railway config plan`   Apply: `railway config apply`
import { defineRailway, github, preserve, project, service } from "railway/iac";

export default defineRailway((ctx) => {
  const api = service("triage-api", {
    source: github("paddymaddy/triage-desk", { branch: "main" }),
    start: "uvicorn api.main:app --host 0.0.0.0 --port $PORT",
    healthcheck: "/health",
    healthcheckTimeout: 30,
    env: {
      TRIAGE_API_TOKEN: preserve(),   // keep the value already set in Railway; never in the repo
    },
  });
  return project("paddymaddy-triage", { resources: [api] });
});
