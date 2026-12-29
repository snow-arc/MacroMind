namespace MacroMind.Api.Extensions;

internal static class DiagnosticsConfiguration
{
    public static void ConfigureMacroMindDiagnostics(this WebApplicationBuilder builder)
    {
        // Hosting start/finish messages include raw query strings, even for rejected profile requests.
        builder.Logging.AddFilter("Microsoft.AspNetCore.Hosting.Diagnostics", LogLevel.Warning);
        builder.Services.AddProblemDetails();
    }
}
