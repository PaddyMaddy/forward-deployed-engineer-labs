using eShop.Catalog.Web.Data;
using eShop.Catalog.Web.Models;
using eShop.Catalog.Web.Services;
using Microsoft.EntityFrameworkCore;

namespace eShop.Catalog.Tests;

public class CatalogServiceTests
{
    private static CatalogDbContext NewDb()
    {
        var db = new CatalogDbContext(new DbContextOptionsBuilder<CatalogDbContext>().UseInMemoryDatabase(Guid.NewGuid().ToString()).Options);
        db.CatalogBrands.Add(new CatalogBrand { Id = 1, Brand = "PaddyMaddy" });
        db.CatalogTypes.Add(new CatalogType { Id = 1, Type = "Mug" });
        for (var i = 1; i <= 12; i++)
            db.CatalogItems.Add(new CatalogItem { Id = i, Name = $"Item {i}", Price = 10 + i, CatalogBrandId = 1, CatalogTypeId = 1, AvailableStock = 5 });
        db.SaveChanges();
        return db;
    }

    [Fact]
    public async Task Paging_returns_the_requested_page_and_the_total()
    {
        var (items, total) = await new CatalogService(NewDb()).GetPageAsync(pageIndex: 1, pageSize: 5);
        Assert.Equal(12, total);
        Assert.Equal(new[] { 6, 7, 8, 9, 10 }, items.Select(i => i.Id));
        Assert.Equal("PaddyMaddy", items[0].CatalogBrand?.Brand);
    }

    [Fact]
    public async Task Find_returns_null_for_unknown_items()
    {
        Assert.Null(await new CatalogService(NewDb()).FindAsync(999));
    }
}
