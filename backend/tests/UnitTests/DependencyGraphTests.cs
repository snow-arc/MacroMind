using System.Xml.Linq;
using Xunit;

namespace MacroMind.UnitTests;

public class DependencyGraphTests
{
    [Fact]
    public void Projects_follow_the_approved_dependency_directions()
    {
        var root = FindBackendRoot();
        var refs = new Dictionary<string, HashSet<string>>(StringComparer.Ordinal)
        {
            ["Domain"] = References("Domain"),
            ["Application"] = References("Application"),
            ["Infrastructure"] = References("Infrastructure"),
            ["Api"] = References("Api")
        };

        Assert.Equal(new[] { "Domain" }, refs["Application"].OrderBy(x => x));
        Assert.Equal(new[] { "Application", "Domain" }, refs["Infrastructure"].OrderBy(x => x));
        Assert.Equal(new[] { "Application", "Infrastructure" }, refs["Api"].OrderBy(x => x));
        Assert.Empty(refs["Domain"]);

        HashSet<string> References(string name)
        {
            var project = Directory.GetFiles(Path.Combine(root, "src"), $"MacroMind.{name}.csproj", SearchOption.AllDirectories).Single();
            return XDocument.Load(project).Descendants("ProjectReference")
                .Select(e => Path.GetFileNameWithoutExtension((string?)e.Attribute("Include") ?? ""))
                .Select(n => n.Replace("MacroMind.", "", StringComparison.Ordinal))
                .ToHashSet(StringComparer.Ordinal);
        }
    }

    private static string FindBackendRoot()
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir is not null && !File.Exists(Path.Combine(dir.FullName, "MacroMind.slnx")))
            dir = dir.Parent;
        return dir?.FullName ?? throw new DirectoryNotFoundException("Could not locate backend/MacroMind.slnx.");
    }
}
