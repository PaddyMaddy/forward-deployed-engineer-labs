# Multi-stage build for the catalogue app (.NET 11). Build: docker build -t eshop-catalog:local .
FROM mcr.microsoft.com/dotnet/sdk:11.0 AS build
WORKDIR /src
COPY src/eShop.Catalog.Web/eShop.Catalog.Web.csproj src/eShop.Catalog.Web/
RUN dotnet restore src/eShop.Catalog.Web/eShop.Catalog.Web.csproj
COPY src/ src/
RUN dotnet publish src/eShop.Catalog.Web/eShop.Catalog.Web.csproj -c Release -o /app --no-restore

FROM mcr.microsoft.com/dotnet/aspnet:11.0 AS final
WORKDIR /app
COPY --from=build /app .
# The .NET images listen on 8080 and define a non-root user (APP_UID)
USER $APP_UID
EXPOSE 8080
# Health: the platform probes GET /healthz (App Service health check, Kubernetes probes); the image has no curl
ENTRYPOINT ["dotnet", "eShop.Catalog.Web.dll"]
