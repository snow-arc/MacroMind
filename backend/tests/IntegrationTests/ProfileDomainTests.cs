using MacroMind.Domain.Profiles;
using Xunit;

namespace MacroMind.IntegrationTests;

public sealed class ProfileDomainTests
{
    [Fact]
    public void TryCreate_accepts_boundary_values_and_preserves_optional_nulls()
    {
        Assert.True(ProfileValues.TryCreate("UTC", 1, 0.01m, 0.01m, null, "maintain", null, out var values));
        Assert.NotNull(values);
        Assert.Null(values.BiologicalSex);
        Assert.Null(values.LeanMassKg);
        Assert.Equal(0.01m, values.HeightCm);
    }

    [Theory]
    [InlineData(0, 170, 70)]
    [InlineData(131, 170, 70)]
    [InlineData(30, 0, 70)]
    [InlineData(30, 300.01, 70)]
    [InlineData(30, 170.001, 70)]
    [InlineData(30, 170, 1000.01)]
    public void TryCreate_rejects_invalid_range_and_precision(int age, decimal height, decimal weight)
    {
        Assert.False(ProfileValues.TryCreate("UTC", age, height, weight, null, "maintain", null, out var values));
        Assert.Null(values);
    }

    [Fact]
    public void TryCreate_rejects_invalid_relationships_enums_and_zone()
    {
        Assert.False(ProfileValues.TryCreate("UTC", 30, 170, 70, null, "other", null, out _));
        Assert.False(ProfileValues.TryCreate("UTC", 30, 170, 70, "unknown", "maintain", null, out _));
        Assert.False(ProfileValues.TryCreate("UTC", 30, 170, 70, null, "maintain", 70.01m, out _));
        Assert.False(ProfileValues.TryCreate("No/Such_Zone", 30, 170, 70, null, "maintain", null, out _));
    }

    [Fact]
    public void Next_increments_revision_and_keeps_effective_date_monotonic_across_local_date_rollback()
    {
        var owner = Guid.NewGuid();
        Assert.True(ProfileValues.TryCreate("America/Los_Angeles", 30, 170, 70, null, "maintain", null, out var values));
        var first = ProfileRevision.Next(owner, null, values, new DateTime(2027, 1, 2, 8, 0, 0, DateTimeKind.Utc));
        var second = ProfileRevision.Next(owner, first, values, new DateTime(2027, 1, 2, 7, 0, 0, DateTimeKind.Utc));

        Assert.Equal(1, first.Revision);
        Assert.Equal(new DateOnly(2027, 1, 2), first.LocalDate);
        Assert.Equal(2, second.Revision);
        Assert.Equal(new DateOnly(2027, 1, 1), second.LocalDate);
        Assert.Equal(first.EffectiveDate, second.EffectiveDate);
    }

    [Fact]
    public void Next_rejects_owner_mismatch_empty_owner_and_non_utc_timestamp()
    {
        Assert.True(ProfileValues.TryCreate("UTC", 30, 170, 70, null, "maintain", null, out var values));
        var first = ProfileRevision.Next(Guid.NewGuid(), null, values, DateTime.SpecifyKind(DateTime.UnixEpoch, DateTimeKind.Utc));

        Assert.Throws<ArgumentException>(() => ProfileRevision.Next(Guid.Empty, null, values, DateTime.UtcNow));
        Assert.Throws<ArgumentException>(() => ProfileRevision.Next(Guid.NewGuid(), first, values, DateTime.UtcNow));
        Assert.Throws<ArgumentException>(() => ProfileRevision.Next(first.OwnerId, first, values, DateTime.SpecifyKind(DateTime.UtcNow, DateTimeKind.Local)));
    }
}
