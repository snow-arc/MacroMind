using MacroMind.Domain.Foods;

namespace MacroMind.Application.Foods;

public sealed record FoodPage(IReadOnlyList<Food> Items, int Page, int PageSize, bool HasNext);
