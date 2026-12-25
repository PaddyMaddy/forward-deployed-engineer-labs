namespace eShop.Catalog.Web.Models;

public class CatalogBrand
{
    public int Id { get; set; }
    public string Brand { get; set; } = "";
}

public class CatalogType
{
    public int Id { get; set; }
    public string Type { get; set; } = "";
}

public class CatalogItem
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public string? Description { get; set; }
    public decimal Price { get; set; }
    public string? PictureFileName { get; set; }
    public int CatalogTypeId { get; set; }
    public CatalogType? CatalogType { get; set; }
    public int CatalogBrandId { get; set; }
    public CatalogBrand? CatalogBrand { get; set; }
    public int AvailableStock { get; set; }
}
