using System.Reflection;
using Jellyfin.Plugin.SSO_Auth.Api;

namespace Jellyfin.Plugin.SSO_Auth.Tests.Config;

/// <summary>
/// The fork keeps the original plug-in's identity: Jellyfin finds the settings file by assembly name,
/// matches the plug-in by GUID, and stores the controller's type name on each SSO user.
/// </summary>
public class PluginIdentityTests
{
    [Fact]
    public void PluginIdIsTheOriginal()
    {
        var plugin = (SSOPlugin)System.Runtime.CompilerServices.RuntimeHelpers.GetUninitializedObject(typeof(SSOPlugin));
        Assert.Equal(Guid.Parse("505ce9d1-d916-42fa-86ca-673ef241d7df"), plugin.Id);
        Assert.Equal("SSO-Auth", plugin.Name);
    }

    [Fact]
    public void AssemblyNameKeepsTheSettingsFileName()
    {
        Assert.Equal("SSO-Auth", typeof(SSOPlugin).Assembly.GetName().Name);
    }

    [Fact]
    public void ControllerTypeNameIsTheStoredProviderId()
    {
        Assert.Equal("Jellyfin.Plugin.SSO_Auth.Api.SSOController", typeof(SSOController).FullName);
    }

    [Fact]
    public void TargetsDotNet10()
    {
        var framework = typeof(SSOPlugin).Assembly.GetCustomAttribute<System.Runtime.Versioning.TargetFrameworkAttribute>();
        Assert.Equal(".NETCoreApp,Version=v10.0", framework?.FrameworkName);
    }
}
