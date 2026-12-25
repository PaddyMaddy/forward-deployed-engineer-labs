using System;
using System.Collections.Generic;
using System.Globalization;

namespace PaddyMaddy.Invoicing
{
    /// <summary>Pure business logic: unchanged by the upgrade (the tests prove it).</summary>
    public static class InvoiceCalculator
    {
        public static decimal Tax(decimal net, decimal rate) =>
            decimal.Round(net * rate, 2, MidpointRounding.AwayFromZero);

        public static decimal Gross(decimal net, decimal rate) => net + Tax(net, rate);

        public static IList<Invoice> Parse(IEnumerable<string> csvLines)
        {
            var list = new List<Invoice>();
            foreach (var line in csvLines)
            {
                if (string.IsNullOrWhiteSpace(line) || line.StartsWith("number")) continue;
                var p = line.Split(',');
                list.Add(new Invoice { Number = p[0], Customer = p[1], State = p[2],
                                       Net = decimal.Parse(p[3], CultureInfo.InvariantCulture) });
            }
            return list;
        }
    }

    [Serializable]
    public class Invoice
    {
        public string Number { get; set; } = "";
        public string Customer { get; set; } = "";
        public string State { get; set; } = "";
        public decimal Net { get; set; }
    }
}
