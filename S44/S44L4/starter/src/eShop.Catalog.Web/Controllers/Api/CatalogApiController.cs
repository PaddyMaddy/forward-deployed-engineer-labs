using eShop.Catalog.Web.Services;
using Microsoft.AspNetCore.Mvc;

namespace eShop.Catalog.Web.Controllers.Api;

[ApiController, Route("api/catalog")]
public class CatalogApiController(ICatalogService service) : ControllerBase
{
    [HttpGet("items")]
    public async Task<IActionResult> Items(int pageSize = 10, int pageIndex = 0)
    {
        var (items, total) = await service.GetPageAsync(pageIndex, pageSize);
        return Ok(new { pageIndex, pageSize, count = total, data = items });
    }

    [HttpGet("items/{id:int}")]
    public async Task<IActionResult> Item(int id) => await service.FindAsync(id) is { } i ? Ok(i) : NotFound();
}
