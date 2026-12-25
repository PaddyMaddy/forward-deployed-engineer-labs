using eShop.Catalog.Web.Models;
using eShop.Catalog.Web.Services;
using Microsoft.AspNetCore.Mvc;

namespace eShop.Catalog.Web.Controllers;

public class CatalogController(ICatalogService service, ILogger<CatalogController> log) : Controller
{
    public async Task<IActionResult> Index(int pageSize = 10, int pageIndex = 0)
    {
        var (items, total) = await service.GetPageAsync(pageIndex, pageSize);
        ViewBag.Total = total;
        return View(items);
    }

    public async Task<IActionResult> Details(int id) =>
        await service.FindAsync(id) is { } item ? View(item) : NotFound();

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit(int id, [Bind("Id,Name,Description,Price,PictureFileName,CatalogTypeId,CatalogBrandId,AvailableStock")] CatalogItem item)
    {
        if (id != item.Id) return BadRequest();
        if (!ModelState.IsValid) return View(item);
        await service.UpdateAsync(item);
        log.LogInformation("Catalog item {Id} updated", item.Id);
        return RedirectToAction(nameof(Index));
    }
}
