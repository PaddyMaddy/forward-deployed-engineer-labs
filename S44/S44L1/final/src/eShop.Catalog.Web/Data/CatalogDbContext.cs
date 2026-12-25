using eShop.Catalog.Web.Models;
using Microsoft.EntityFrameworkCore;

namespace eShop.Catalog.Web.Data;

// EF6 DbContext moved to EF Core. Table names kept as in the legacy database so the data migration is a copy, not a reshape.
public class CatalogDbContext(DbContextOptions<CatalogDbContext> options) : DbContext(options)
{
    public DbSet<CatalogItem> CatalogItems => Set<CatalogItem>();
    public DbSet<CatalogBrand> CatalogBrands => Set<CatalogBrand>();
    public DbSet<CatalogType> CatalogTypes => Set<CatalogType>();

    protected override void OnModelCreating(ModelBuilder b)
    {
        b.Entity<CatalogItem>(e =>
        {
            e.ToTable("Catalog");
            e.Property(i => i.Name).HasMaxLength(50).IsRequired();
            e.Property(i => i.Price).HasPrecision(18, 2);
        });
        b.Entity<CatalogBrand>().ToTable("CatalogBrand").Property(x => x.Brand).HasMaxLength(100);
        b.Entity<CatalogType>().ToTable("CatalogType").Property(x => x.Type).HasMaxLength(100);
    }
}
