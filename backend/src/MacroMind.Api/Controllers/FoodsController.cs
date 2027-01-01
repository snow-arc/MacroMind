using MacroMind.Api.Auth;
using MacroMind.Api.DTOs.Foods;
using MacroMind.Api.Extensions;
using MacroMind.Api.Policies;
using MacroMind.Api.Serialization.Foods;
using MacroMind.Api.Validators.Foods;
using MacroMind.Application.Foods;
using MacroMind.Domain.Foods;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Cors;
using Microsoft.AspNetCore.Mvc;

namespace MacroMind.Api.Controllers;

[Route(FoodHttpPolicy.Path)]
[Tags("Foods")]
[Authorize(Policy = SubjectAuthorization.Policy)]
[EnableCors(FoodHttpPolicy.BrowserPolicy)]
[FoodStorageErrors]
public sealed class FoodsController(FoodCatalogService foods) : ControllerBase
{
    [HttpGet]
    [ProducesResponseType<FoodPageDto>(StatusCodes.Status200OK, "application/json")]
    public async Task<IResult> SearchAsync()
    {
        if (!User.TryGetSubject(out var subject))
            return Results.Unauthorized();
        if (!FoodRequestValidator.TryReadSearch(Request, out var query, out var page, out var pageSize))
            return Results.BadRequest();

        var result = await foods.SearchAsync(subject, query, page, pageSize, HttpContext.RequestAborted);
        return Results.Ok(new FoodPageDto(result.Items.Select(FoodResponseDto.From).ToArray(),
            result.Page, result.PageSize, result.HasNext));
    }

    [HttpGet("{id:guid}")]
    [ProducesResponseType<FoodResponseDto>(StatusCodes.Status200OK, "application/json")]
    public async Task<IResult> FindAsync([FromRoute] Guid id)
    {
        if (!User.TryGetSubject(out var subject))
            return Results.Unauthorized();
        if (id == Guid.Empty || Request.QueryString.HasValue)
            return Results.BadRequest();

        return Respond(await foods.FindAsync(subject, id, HttpContext.RequestAborted));
    }

    [HttpGet("barcode/{gtin}")]
    [ProducesResponseType<FoodResponseDto>(StatusCodes.Status200OK, "application/json")]
    public async Task<IResult> BarcodeAsync([FromRoute] string gtin)
    {
        if (!User.TryGetSubject(out var subject))
            return Results.Unauthorized();
        if (Request.QueryString.HasValue || Gtin.Normalize(gtin) is not { } canonical)
            return Results.BadRequest();

        return Respond(await foods.FindByGtinAsync(subject, canonical, HttpContext.RequestAborted));
    }

    [HttpPost("custom")]
    [ProducesResponseType<FoodResponseDto>(StatusCodes.Status201Created, "application/json")]
    public Task<IResult> CreateAsync() => WriteAsync(null);

    [HttpPut("custom/{id:guid}")]
    [ProducesResponseType<FoodResponseDto>(StatusCodes.Status200OK, "application/json")]
    public Task<IResult> ReplaceAsync([FromRoute] Guid id) => WriteAsync(id);

    [HttpDelete("custom/{id:guid}")]
    public async Task<IResult> DeleteAsync([FromRoute] Guid id)
    {
        if (!User.TryGetSubject(out var subject))
            return Results.Unauthorized();
        if (id == Guid.Empty || Request.QueryString.HasValue)
            return Results.BadRequest();

        return await foods.DeleteAsync(subject, id, HttpContext.RequestAborted)
            ? Results.NoContent() : Results.NotFound();
    }

    private async Task<IResult> WriteAsync(Guid? id)
    {
        if (!User.TryGetSubject(out var subject))
            return Results.Unauthorized();
        if (id == Guid.Empty || Request.QueryString.HasValue)
            return Results.BadRequest();
        if (!Request.HasJsonContentType())
            return Results.StatusCode(StatusCodes.Status415UnsupportedMediaType);

        var token = HttpContext.RequestAborted;
        var input = await FoodRequestReader.ReadAsync(Request, token);
        if (input is null || FoodRequestValidator.ToValues(input) is not { } values)
            return Results.BadRequest();

        if (id is { } existingId)
            return Respond(await foods.ReplaceAsync(subject, existingId, values, token));

        var created = await foods.CreateAsync(subject, values, token);
        var location = $"{Request.PathBase}{FoodHttpPolicy.Path}/{created.Id:D}";
        return Results.Created(location, FoodResponseDto.From(created));
    }

    private static IResult Respond(Food? food) =>
        food is null ? Results.NotFound() : Results.Ok(FoodResponseDto.From(food));
}
