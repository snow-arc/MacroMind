using MacroMind.Application.Foods;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;

namespace MacroMind.Api.Policies;

[AttributeUsage(AttributeTargets.Class)]
internal sealed class FoodStorageErrorsAttribute : ExceptionFilterAttribute
{
    public override void OnException(ExceptionContext context)
    {
        var status = context.Exception switch
        {
            CustomGtinConflictException => StatusCodes.Status409Conflict,
            FoodStoreUnavailableException => StatusCodes.Status503ServiceUnavailable,
            _ => 0
        };
        if (status != 0)
            context.Result = new StatusCodeResult(status);
    }
}
