using eShop.Catalog.Web.Controllers;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Extensions.FileProviders;

namespace eShop.Catalog.Tests;

public class PicControllerTests
{
    private sealed class Env(string root) : IWebHostEnvironment
    {
        public string WebRootPath { get; set; } = root;
        public IFileProvider WebRootFileProvider { get; set; } = new NullFileProvider();
        public string ApplicationName { get; set; } = "test";
        public IFileProvider ContentRootFileProvider { get; set; } = new NullFileProvider();
        public string ContentRootPath { get; set; } = root;
        public string EnvironmentName { get; set; } = "Test";
    }

    [Fact]
    public void Path_traversal_is_not_possible()
    {
        var root = Directory.CreateTempSubdirectory().FullName;
        Directory.CreateDirectory(Path.Combine(root, "Pics"));
        File.WriteAllBytes(Path.Combine(root, "Pics", "1.png"), [1, 2, 3]);
        var c = new PicController(new Env(root));
        Assert.IsType<PhysicalFileResult>(c.Index("1.png"));
        Assert.IsType<PhysicalFileResult>(c.Index("../../Pics/1.png"));     // reduced to 1.png
        Assert.IsType<NotFoundResult>(c.Index("../appsettings.json"));
    }
}
