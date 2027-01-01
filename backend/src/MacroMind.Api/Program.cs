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
builder.Services.AddFoodCors();
builder.Services.AddControllers();

if (builder.Environment.IsDevelopment())
{
    builder.Services.AddOpenApi();
}

var app = builder.Build();
app.UseAuthResponseHeaders();
app.UseProfileResponseHeadersAndOriginGuard();
app.UseFoodResponseHeadersAndOriginGuard();
app.UseExceptionHandler();
app.UseMacroMindAuth();
app.UseMiddleware<AuthDependencyExceptionMiddleware>();
app.MapControllers();
app.MapProfileOptions();
app.MapFoodOptions();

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
