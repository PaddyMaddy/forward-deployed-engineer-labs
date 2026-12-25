# eShop modernization engagement: .NET Framework 4.7.2 MVC to .NET 11 on Azure (Harbor Home Goods, sample client)

The legacy app is Microsoft's eShopModernizing sample (MIT license, archived, which suits a legacy system); only the files
the assessment needs are downloaded by `tools/get_eshop.py`. `src/` and `tests/` hold the upgraded application as it
evolves lecture by lecture, `tools/` our scripts, `docs/` the engagement documents, `infra/` (later) the Azure templates.

Building `src/` needs the .NET 11 SDK (and Visual Studio 2026 or VS Code with C# Dev Kit); the Python tools need Python 3.13.
