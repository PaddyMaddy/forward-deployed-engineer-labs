# Engagement brief: catalog app modernization (Harbor Home Goods, sample client)

| Goal | Measure | Today | Target |
|---|---|---|---|
| Leave Windows-only hosting | App runs in Linux containers on Azure | IIS on Windows Server VMs | Azure App Service for Containers (AKS later) |
| Supported, patched stack | Framework support and known advisories | .NET Framework 4.7.2, 2 advisories | .NET 11, 0 known high/critical advisories |
| Faster releases | Lead time for a catalog change | 3 weeks, manual deploy | same day, CI/CD |
| Help back-office staff | Time to write a product description | about 15 minutes | under 2 minutes with an assistant, staff approve |

Scope: the catalog MVC app, its SQL Server database, CI/CD, Azure deployment (with an AWS mapping for the client's second
region), a catalog assistant with SSO. Out of scope: the WebForms and WCF parts of the legacy solution.
Constraints: every AI-made change is reviewed by a person and covered by a test; production data stays in the client's tenant.
