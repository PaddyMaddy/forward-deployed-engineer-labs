using PaddyMaddy.Invoicing;
using Xunit;

// Expected values recorded from the .NET Framework 4.8 build before the upgrade (golden values).
public class InvoiceCalculatorTests
{
    [Theory]
    [InlineData("12500.00", "0.0825", "1031.25", "13531.25")]
    [InlineData("18700.50", "0.0825", "1542.79", "20243.29")]
    [InlineData("22000.00", "0", "0.00", "22000.00")]
    [InlineData("15000.00", "0.065", "975.00", "15975.00")]
    [InlineData("0.10", "0.0825", "0.01", "0.11")]
    public void SameResultsAsBeforeTheUpgrade(string net, string rate, string tax, string gross)
    {
        decimal n = decimal.Parse(net), r = decimal.Parse(rate);
        Assert.Equal(decimal.Parse(tax), InvoiceCalculator.Tax(n, r));
        Assert.Equal(decimal.Parse(gross), InvoiceCalculator.Gross(n, r));
    }

    [Fact]
    public void ParsesTheCsvWithInvariantCulture()
    {
        var list = InvoiceCalculator.Parse(new[] { "number,customer,state,net", "X,Y (sample),WA,1234.50" });
        Assert.Single(list);
        Assert.Equal(1234.50m, list[0].Net);
    }
}
