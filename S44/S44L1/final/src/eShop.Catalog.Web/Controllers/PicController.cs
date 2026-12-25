using Microsoft.AspNetCore.Mvc;

namespace eShop.Catalog.Web.Controllers;

// Carried over by the upgrade with a System.Web leftover: this does NOT compile on .NET 11 (fixed in the next step).
public class PicController : Controller
{
    [HttpGet("items/{id:int}/pic")]
    public IActionResult Index(string fileName)
    {
        var path = System.Web.HttpContext.Current.Server.MapPath("~/Pics/" + fileName);
        return PhysicalFile(path, "image/png");
    }
}
