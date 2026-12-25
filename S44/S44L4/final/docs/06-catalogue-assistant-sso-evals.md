# Catalog assistant: SSO for back-office users, and evals

## Sign-in (Microsoft Entra ID)
- App registration "eshop-catalog-assistant", Application ID URI api://eshop-catalog-assistant, app roles
  Catalog.Reader and Catalog.Editor assigned to security groups (Enterprise applications > Users and groups).
- The back-office web app signs users in (OIDC, Microsoft Identity platform) and calls the API with an access token.
- The API validates every token: RS256 signature with the tenant's keys (JWKS), issuer
  https://login.microsoftonline.com/<tenant>/v2.0, audience, expiry, and the roles claim per endpoint.
- In .NET the same is `AddMicrosoftIdentityWebApi` (Microsoft.Identity.Web) plus `[Authorize(Roles = "Catalog.Editor")]`.

## What the assistant may do
Answer catalog questions from the database (prices and stock are computed, never generated) and draft product
descriptions that a Catalog.Editor reviews; drafts are never saved by the assistant. A guardrail lists unsupported
claims (waterproof, handmade, best ...) that are not in the item's own data.

## Evals (python -m assistant.evals)
6 Q&A cases (item ids and facts must match the database), 8 drafts (facts present, no unsupported claims, under 300
characters), 1 guardrail case (a bad draft must be caught). Run on every change and before switching models.
