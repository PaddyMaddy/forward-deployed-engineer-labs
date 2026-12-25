using Microsoft.AspNetCore.Mvc;

namespace eShop.Catalog.Web.Controllers;

// Fixed: the legacy Server.MapPath call (ASP.NET 4.x) replaced by IWebHostEnvironment,
// and the file name is reduced to a bare name so "../" cannot escape the Pics folder.
public class PicController(IWebHostEnvironment env) : Controller
{
    [HttpGet("items/{id:int}/pic")]
    public IActionResult Index(string fileName)
    {
        var safe = Path.GetFileName(fileName);
        var path = Path.Combine(env.WebRootPath, "Pics", safe);
        return System.IO.File.Exists(path) ? PhysicalFile(path, "image/png") : NotFound();
    }
}
