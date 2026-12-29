using MacroMind.Api.Auth;
using MacroMind.Api.Extensions;
using MacroMind.Api.Middleware;
using MacroMind.Application;
using MacroMind.Infrastructure;

var builder = WebApplication.CreateBuilder(args);
builder.ConfigureMacroMindDiagnostics();
builder.Services.AddApplication();
builder.Services.AddInfrastructure(builder.Configuration);
builder.Services.AddMacroMindAuth();
builder.Services.AddProfileCors();
builder.Services.AddControllers();

if (builder.Environment.IsDevelopment())
{
    builder.Services.AddOpenApi();
}

var app = builder.Build();
app.UseAuthResponseHeaders();
app.UseProfileResponseHeadersAndOriginGuard();
app.UseExceptionHandler();
app.UseMacroMindAuth();
app.UseMiddleware<AuthDependencyExceptionMiddleware>();
app.MapMacroMindAuth();
app.MapControllers();
app.MapProfileOptions();

if (app.Environment.IsDevelopment())
{
    app.MapOpenApi("/openapi/{documentName}.json").AllowAnonymous();
    app.UseSwaggerUI(options =>
    {
        options.SwaggerEndpoint("/openapi/v1.json", "MacroMind API v1");
        options.ConfigObject.ValidatorUrl = "none"; // Do not use the external Swagger validator.
    });
}

app.Run();

public partial class Program { }
