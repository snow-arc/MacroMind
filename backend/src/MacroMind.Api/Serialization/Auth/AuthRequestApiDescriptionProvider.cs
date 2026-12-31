using MacroMind.Api.Policies;
using Microsoft.AspNetCore.Mvc.Abstractions;
using Microsoft.AspNetCore.Mvc.ApiExplorer;
using Microsoft.AspNetCore.Mvc.ModelBinding;

namespace MacroMind.Api.Serialization.Auth;

// MVC's API explorer doesn't infer a request schema from routing metadata alone.
internal sealed class AuthRequestApiDescriptionProvider(IModelMetadataProvider models) : IApiDescriptionProvider
{
    public int Order => 0;

    public void OnProvidersExecuting(ApiDescriptionProviderContext context) { }

    public void OnProvidersExecuted(ApiDescriptionProviderContext context)
    {
        foreach (var description in context.Results)
        {
            var request = description.ActionDescriptor.EndpointMetadata.OfType<AuthJsonRequestAttribute>().SingleOrDefault();
            if (request is null)
                continue;

            description.ParameterDescriptions.Add(new ApiParameterDescription
            {
                Name = "body",
                Type = request.RequestType,
                Source = BindingSource.Body,
                IsRequired = !request.IsOptional,
                ModelMetadata = models.GetMetadataForType(request.RequestType),
                ParameterDescriptor = new ParameterDescriptor { Name = "body", ParameterType = request.RequestType }
            });
            foreach (var contentType in request.ContentTypes)
                description.SupportedRequestFormats.Add(new ApiRequestFormat { MediaType = contentType });
        }
    }
}
