using System;
using System.Collections.Generic;
using System.Configuration;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Net;
using System.Runtime.Serialization.Formatters.Binary;
using Newtonsoft.Json;

namespace PaddyMaddy.Invoicing
{
    // .NET Framework 4.8 console app, as found. Blockers for modern .NET: BinaryFormatter (removed in .NET 9),
    // WebClient (obsolete), ConfigurationManager + App.config, packages.config, old-style project file.
    class Program
    {
        static void Main()
        {
            var rates = new Dictionary<string, decimal>();
            foreach (var key in ConfigurationManager.AppSettings.AllKeys.Where(k => k.StartsWith("TaxRate.")))
                rates[key.Substring(8)] = decimal.Parse(ConfigurationManager.AppSettings[key], CultureInfo.InvariantCulture);

            var invoices = InvoiceCalculator.Parse(File.ReadAllLines("invoices.csv"));
            var report = invoices.Select(i => new {
                i.Number, i.Customer, i.Net,
                Tax = InvoiceCalculator.Tax(i.Net, rates.ContainsKey(i.State) ? rates[i.State] : 0m),
                Gross = InvoiceCalculator.Gross(i.Net, rates.ContainsKey(i.State) ? rates[i.State] : 0m) }).ToList();

            using (var fs = File.Create(Path.Combine(Path.GetTempPath(), "paddymaddy-invoice-cache.bin")))
                new BinaryFormatter().Serialize(fs, invoices.ToList());

            string fxNote;
            try
            {
                using (var web = new WebClient())
                    fxNote = web.DownloadString(ConfigurationManager.AppSettings["ExchangeRatesUrl"]).Length > 0 ? "exchange rates loaded" : "empty";
            }
            catch (WebException)
            {
                fxNote = "exchange rates offline (expected in the lab)";
            }

            foreach (var r in report)
                Console.WriteLine(string.Format("{0} {1,-28} net {2,10:N2}  tax {3,9:N2}  gross {4,10:N2}", r.Number, r.Customer, r.Net, r.Tax, r.Gross));
            Console.WriteLine(string.Format("TOTAL gross {0:N2} ({1} invoices); {2}", report.Sum(r => r.Gross), report.Count, fxNote));
            Console.WriteLine(JsonConvert.SerializeObject(report[0]));
        }
    }
}
