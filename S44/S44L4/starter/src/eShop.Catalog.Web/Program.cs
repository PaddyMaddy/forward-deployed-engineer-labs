using eShop.Catalog.Web.Data;
using eShop.Catalog.Web.Services;
using Azure.Monitor.OpenTelemetry.AspNetCore;
using Microsoft.EntityFrameworkCore;

// Replaces Global.asax (Application_Start), App_Start/*Config.cs and Autofac.Mvc5 registration.
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllersWithViews();
builder.Services.AddDbContext<CatalogDbContext>(o => o.UseSqlServer(builder.Configuration.GetConnectionString("CatalogDb")));
builder.Services.AddScoped<ICatalogService, CatalogService>();
builder.Services.AddHealthChecks().AddDbContextCheck<CatalogDbContext>();
if (!string.IsNullOrEmpty(builder.Configuration["APPLICATIONINSIGHTS_CONNECTION_STRING"]))
    builder.Services.AddOpenTelemetry().UseAzureMonitor();          // replaces the classic Application Insights Web SDK

var app = builder.Build();
if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Home/Error");
    app.UseHsts();
}
app.UseStaticFiles();
app.UseRouting();
app.MapHealthChecks("/healthz");
app.MapControllerRoute("default", "{controller=Catalog}/{action=Index}/{id?}");
app.Run();

public partial class Program;   // lets the integration tests start the app
