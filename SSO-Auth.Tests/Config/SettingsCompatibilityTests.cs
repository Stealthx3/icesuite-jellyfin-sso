using System.Xml;
using System.Xml.Linq;
using System.Xml.Serialization;
using Jellyfin.Plugin.SSO_Auth.Config;

namespace Jellyfin.Plugin.SSO_Auth.Tests.Config;

/// <summary>
/// A settings file in the original 9p4 plug-in's format must load unchanged, so existing providers and
/// user links survive the switch to this fork. Jellyfin's <c>IXmlSerializer</c> is a thin wrapper over
/// <see cref="XmlSerializer"/>, which these tests use directly.
/// </summary>
public class SettingsCompatibilityTests
{
    private static readonly string[] FixtureNames =
    {
        "original-4.0.0.4-settings.xml",
    };

    public static TheoryData<string> Fixtures()
    {
        var data = new TheoryData<string>();
        foreach (var name in FixtureNames)
        {
            data.Add(name);
        }

        // Settings files written by the original plug-in in the lab, if any were captured.
        var labDir = Path.Combine(AppContext.BaseDirectory, "Fixtures", "lab");
        if (Directory.Exists(labDir))
        {
            foreach (var file in Directory.GetFiles(labDir, "*.xml"))
            {
                data.Add(Path.Combine("lab", Path.GetFileName(file)));
            }
        }

        return data;
    }

    [Fact]
    public void OriginalFileLoadsEveryProviderOptionAndLink()
    {
        var config = Load("original-4.0.0.4-settings.xml");

        var oid = Assert.Single(config.OidConfigs);
        Assert.Equal("keycloak", oid.Key);
        Assert.Equal("https://sso.example.com/realms/example", oid.Value.OidEndpoint);
        Assert.Equal("jellyfin", oid.Value.OidClientId);
        Assert.Equal("PLACEHOLDER-SECRET", oid.Value.OidSecret);
        Assert.True(oid.Value.Enabled);
        Assert.True(oid.Value.EnableAuthorization);
        Assert.False(oid.Value.EnableAllFolders);
        Assert.Equal(new[] { "00000000000000000000000000000001", "00000000000000000000000000000002" }, oid.Value.EnabledFolders);
        Assert.Equal(new[] { "jellyfin-admin" }, oid.Value.AdminRoles);
        Assert.Equal(new[] { "jellyfin-user", "jellyfin-admin" }, oid.Value.Roles);
        Assert.True(oid.Value.EnableFolderRoles);
        Assert.True(oid.Value.EnableLiveTvRoles);
        Assert.Equal(new[] { "jellyfin-livetv" }, oid.Value.LiveTvRoles);
        Assert.Equal(new[] { "jellyfin-admin" }, oid.Value.LiveTvManagementRoles);
        var map = Assert.Single(oid.Value.FolderRoleMapping);
        Assert.Equal("kids", map.Role);
        Assert.Equal(new[] { "00000000000000000000000000000002" }, map.Folders);
        Assert.Equal("realm_access.roles", oid.Value.RoleClaim);
        Assert.Equal(new[] { "roles" }, oid.Value.OidScopes);
        Assert.Equal("Jellyfin.Server.Implementations.Users.DefaultAuthenticationProvider", oid.Value.DefaultProvider);
        Assert.Equal("https", oid.Value.SchemeOverride);
        Assert.Equal(443, oid.Value.PortOverride);
        Assert.True(oid.Value.NewPath);
        Assert.Equal("preferred_username", oid.Value.DefaultUsernameClaim);
        Assert.Equal("@{picture}", oid.Value.AvatarUrlFormat);
        Assert.True(oid.Value.DisablePushedAuthorization);
        Assert.Equal(2, oid.Value.CanonicalLinks.Count);
        Assert.Equal(Guid.Parse("11111111-1111-1111-1111-111111111111"), oid.Value.CanonicalLinks["first-user"]);
        Assert.Equal(Guid.Parse("22222222-2222-2222-2222-222222222222"), oid.Value.CanonicalLinks["second-user"]);

        var saml = Assert.Single(config.SamlConfigs);
        Assert.Equal("example-saml", saml.Key);
        Assert.Equal("jellyfin-saml", saml.Value.SamlClientId);
        Assert.False(saml.Value.Enabled);
        Assert.Null(saml.Value.PortOverride);
        Assert.Equal(Guid.Parse("33333333-3333-3333-3333-333333333333"), saml.Value.CanonicalLinks["saml-user"]);
    }

    [Theory]
    [MemberData(nameof(Fixtures))]
    public void OriginalFileRoundTripsWithoutChange(string fixture)
    {
        var original = XDocument.Load(FixturePath(fixture));
        var config = Load(fixture);

        var written = Write(config);

        Assert.True(
            XNode.DeepEquals(Normalise(original), Normalise(written)),
            $"Re-serialised settings differ from {fixture}:\n{written}");
    }

    private static PluginConfiguration Load(string fixture)
    {
        using var stream = File.OpenRead(FixturePath(fixture));
        var serializer = new XmlSerializer(typeof(PluginConfiguration));
        return (PluginConfiguration)serializer.Deserialize(stream)!;
    }

    private static XDocument Write(PluginConfiguration config)
    {
        var serializer = new XmlSerializer(typeof(PluginConfiguration));
        using var buffer = new MemoryStream();
        using (var writer = XmlWriter.Create(buffer, new XmlWriterSettings { Indent = true }))
        {
            serializer.Serialize(writer, config);
        }

        buffer.Position = 0;
        return XDocument.Load(buffer);
    }

    private static string FixturePath(string fixture) => Path.Combine(AppContext.BaseDirectory, "Fixtures", fixture);

    // Compare elements and values only: whitespace and namespace-declaration order are not format.
    private static XElement Normalise(XDocument document)
    {
        static XElement Strip(XElement element) => new(
            element.Name,
            element.Attributes().Where(a => !a.IsNamespaceDeclaration).OrderBy(a => a.Name.ToString()),
            element.HasElements ? element.Elements().Select(Strip) : (object)element.Value);

        return Strip(document.Root!);
    }
}
