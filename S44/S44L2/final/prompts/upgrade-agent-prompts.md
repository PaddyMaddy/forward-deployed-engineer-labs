# Prompts for the upgrade agent

1. "Upgrade eShopLegacyMVC to .NET 11 (net11.0) as an ASP.NET Core MVC app. Keep routes, views and the database schema.
   Replace Autofac.Mvc5 with the built-in dependency injection and EF6 with EF Core; keep table names. One commit per task."
2. "List every place that still uses System.Web or HttpContext.Current and propose the ASP.NET Core replacement."
3. "Which packages have known vulnerabilities after the upgrade? Propose versions or replacements; do not change code yet."
