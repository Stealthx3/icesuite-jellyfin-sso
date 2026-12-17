namespace Jellyfin.Plugin.SSO_Auth.Tests.Api;

/// <summary>
/// Jellyfin 12 ignores the legacy <c>X-Emby-Authorization</c> header by default, so the generated
/// linking page must send the token in <c>Authorization</c>. Port of K0lin/jellyfin-plugin-sso d291b1c.
/// </summary>
public class LinkingPageTests
{
    [Theory]
    [InlineData("oid")]
    [InlineData("saml")]
    public void LinkingPageSendsTheCurrentAuthorizationHeader(string mode)
    {
        var page = WebResponse.Generator("data", "provider", "https://media.example.com", mode, isLinking: true);

        Assert.Contains("setRequestHeader(\n           'Authorization',", page.Replace("\r\n", "\n"), StringComparison.Ordinal);
        Assert.DoesNotContain("X-Emby-Authorization", page, StringComparison.Ordinal);
    }

    [Fact]
    public void BundledApiClientSendsTheCurrentAuthorizationHeader()
    {
        var assembly = typeof(SSOPlugin).Assembly;
        using var stream = assembly.GetManifestResourceStream("Jellyfin.Plugin.SSO_Auth.Views.jellyfin-apiClient.esm.min.js");
        Assert.NotNull(stream);
        using var reader = new StreamReader(stream);
        var script = reader.ReadToEnd();

        Assert.Contains("e.Authorization=a", script, StringComparison.Ordinal);
    }
}
