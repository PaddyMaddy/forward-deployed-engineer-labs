using System.Globalization;
using System.Text.Json;
using Microsoft.Extensions.Configuration;
using PaddyMaddy.Invoicing;

// .NET 10 version: appsettings.json instead of App.config, HttpClient instead of WebClient,
// System.Text.Json instead of BinaryFormatter (removed from .NET 9) and Newtonsoft.Json.
var config = new ConfigurationBuilder().SetBasePath(AppContext.BaseDirectory).AddJsonFile("appsettings.json").Build();
var rates = config.GetSection("TaxRates").GetChildren()
                  .ToDictionary(c => c.Key, c => decimal.Parse(c.Value!, CultureInfo.InvariantCulture));
var invoices = InvoiceCalculator.Parse(File.ReadAllLines(Path.Combine(AppContext.BaseDirectory, "invoices.csv")));

var report = invoices.Select(i => new {
    i.Number, i.Customer, i.Net,
    Tax = InvoiceCalculator.Tax(i.Net, rates.GetValueOrDefault(i.State)),
    Gross = InvoiceCalculator.Gross(i.Net, rates.GetValueOrDefault(i.State)) }).ToList();

var cacheFile = Path.Combine(Path.GetTempPath(), "paddymaddy-invoice-cache.json");
File.WriteAllText(cacheFile, JsonSerializer.Serialize(report));        // was: BinaryFormatter.Serialize

string fxNote;
try
{
    using var http = new HttpClient { Timeout = TimeSpan.FromSeconds(3) };
    fxNote = (await http.GetStringAsync(config["ExchangeRatesUrl"])).Length > 0 ? "exchange rates loaded" : "empty";
}
catch (Exception e) when (e is HttpRequestException or TaskCanceledException)
{
    fxNote = "exchange rates offline (expected in the lab)";
}

foreach (var r in report)
    Console.WriteLine($"{r.Number} {r.Customer,-28} net {r.Net,10:N2}  tax {r.Tax,9:N2}  gross {r.Gross,10:N2}");
Console.WriteLine($"TOTAL gross {report.Sum(r => r.Gross):N2} ({report.Count} invoices); {fxNote}");
Console.WriteLine(JsonSerializer.Serialize(report[0]));
