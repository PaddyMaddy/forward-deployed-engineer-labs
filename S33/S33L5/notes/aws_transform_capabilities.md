# AWS Transform in November 2026: what each part does (from the official FAQ and user guide history)

| Capability | What it does | How you use it |
|---|---|---|
| AWS Transform for mainframe | Assessment, business-function mapping, business-rule extraction with traceability to source; **refactor** (COBOL to Java, functional equivalence) or **reimagine** (requirements for a cloud-native rebuild, handed to Kiro or other IDEs through MCP) | Web application (console.aws.amazon.com/transform), sign-in with IAM Identity Center or Okta / Microsoft Entra federation; source from an S3 bucket |
| AWS Transform for Windows | .NET modernization agent (.NET Framework 3.5+, .NET Core 3.1, .NET 5-7 to cross-platform .NET 8 / .NET 10, .NET 11 support added Nov 2026) and SQL Server to Aurora PostgreSQL | Web application; Visual Studio IDE for selected projects |
| AWS Transform for migrations (VMware and other hypervisors) | Discovery, wave planning, network conversion to VPCs (CDK, CloudFormation, Terraform or LZA), rehost to EC2, Outposts or Local Zones; includes AWS Transform MGN | Web application, discovery tool in your data center |
| AWS Transform custom | Organization-specific code transformations (Java, Node.js, Python upgrades, framework or runtime migrations) from transformation definitions that learn from examples and feedback; definitions can be shared across accounts (AWS RAM) | `atx` CLI (e.g. `atx custom def ...`) |
| Continuous modernization | Tech-debt and security analyses across repositories, grouped findings, remediation plans, autonomous fixes you approve | Web application, CLI (`atx ct ...`), Kiro power / MCP server |

"Agentic factories" in this course = AWS Transform custom + continuous modernization running many transformations as a pipeline.
Pricing and regions change: check the pricing page before a project. Nothing here replaces your own equivalence tests.
