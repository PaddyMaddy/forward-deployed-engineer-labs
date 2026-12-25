"use client";
import { EventType, type AuthenticationResult } from "@azure/msal-browser";
import { MsalProvider } from "@azure/msal-react";
import { type ReactNode, useEffect, useState } from "react";
import { AUTH_MODE, msalInstance } from "@/lib/authConfig";

export function Providers({ children }: { children: ReactNode }) {
  const [ready, setReady] = useState(AUTH_MODE === "dev");
  useEffect(() => {
    if (AUTH_MODE === "dev") return;
    const pca = msalInstance();
    pca.initialize().then(() => {
      pca.addEventCallback((e) => {
        if (e.eventType === EventType.LOGIN_SUCCESS && e.payload) {
          pca.setActiveAccount((e.payload as AuthenticationResult).account);
        }
      });
      setReady(true);
    });
  }, []);
  if (!ready) return <p className="muted">Starting sign-in...</p>;
  return AUTH_MODE === "dev" ? <>{children}</> : <MsalProvider instance={msalInstance()}>{children}</MsalProvider>;
}
