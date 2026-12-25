using eShop.Catalog.Web.Data;
using eShop.Catalog.Web.Models;
using Microsoft.EntityFrameworkCore;

namespace eShop.Catalog.Web.Services;

public interface ICatalogService
{
    Task<(IReadOnlyList<CatalogItem> Items, int Total)> GetPageAsync(int pageIndex, int pageSize);
    Task<CatalogItem?> FindAsync(int id);
    Task UpdateAsync(CatalogItem item);
}

public class CatalogService(CatalogDbContext db) : ICatalogService
{
    public async Task<(IReadOnlyList<CatalogItem>, int)> GetPageAsync(int pageIndex, int pageSize)
    {
        var total = await db.CatalogItems.CountAsync();
        var items = await db.CatalogItems.Include(i => i.CatalogBrand).Include(i => i.CatalogType)
            .OrderBy(i => i.Id).Skip(pageIndex * pageSize).Take(pageSize).AsNoTracking().ToListAsync();
        return (items, total);
    }

    public Task<CatalogItem?> FindAsync(int id) =>
        db.CatalogItems.Include(i => i.CatalogBrand).Include(i => i.CatalogType).FirstOrDefaultAsync(i => i.Id == id);

    public async Task UpdateAsync(CatalogItem item)
    {
        db.CatalogItems.Update(item);
        await db.SaveChangesAsync();
    }
}
