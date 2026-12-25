// test fixture, not real code
using System.Web;
using System.Web.Mvc;
public class HomeController : Controller
{
    public string Path() => HttpContext.Current.Request.Path;
    public string Pics() => Server.MapPath("~/Pics");
}
