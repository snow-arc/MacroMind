using Microsoft.AspNetCore.Http.Metadata;

namespace MacroMind.Api.Policies;

// Keep content-type matching at routing, not in an MVC binding or action filter.
[AttributeUsage(AttributeTargets.Method)]
internal sealed class AuthJsonRequestAttribute(Type requestType) : Attribute, IAcceptsMetadata
{
    public IReadOnlyList<string> ContentTypes { get; } = ["application/json"];
    public Type RequestType { get; } = requestType;
    public bool IsOptional => false;
}
