<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Migrating to `pain001-sdk-dotnet`

This guide covers moving to `Pain001.Sdk` from raw
`System.Net.Http.HttpClient` calls or from an NSwag / OpenAPI Generator
C# client, and notes compatibility across `0.0.x` releases.

## From raw `HttpClient`

Hand-written `HttpClient` calls have to serialise snake_case JSON,
distinguish HTTP 422 generation refusals from schema or transport
errors, handle non-JSON proxy error pages without crashing inside
`JsonDocument.Parse`, and avoid leaking payment payloads into exception
messages or logs.

Before (raw `HttpClient`):

```csharp
using var http = new HttpClient { BaseAddress = new Uri("http://127.0.0.1:8000") };
http.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", apiKey);
var payload = JsonSerializer.Serialize(new
{
    content = csv,
    filename = "payments.csv",
    message_type = "pain.001.001.09",
});
using var response = await http.PostAsync(
    "/api/v1/ui/generate",
    new StringContent(payload, Encoding.UTF8, "application/json"));
string raw = await response.Content.ReadAsStringAsync();
```

After (`Pain001.Sdk`):

```csharp
var options = new Pain001ClientOptions
{
    BaseAddress = new Uri("http://127.0.0.1:8000"),
    ApiKey = apiKey,
    Timeout = TimeSpan.FromSeconds(30),
};
using var client = new Pain001Client(httpClient, options);

try
{
    UiGenerateResponse result = await client.GenerateAsync(
        csv, "payments.csv", MessageTypes.Pain001V09, cancellationToken: ct);
    string xml = result.Xml;
}
catch (Pain001GenerationRefusedException refused)
{
    foreach (RowError err in refused.Response.ValidationErrors ?? [])
    {
        Console.Error.WriteLine($"{err.Field}: {err.Message}");
    }
}
```

Key differences:

- Works cleanly with `IHttpClientFactory`: passing your own `HttpClient`
  never mutates `DefaultRequestHeaders` or disposes the shared instance.
- HTTP 422 generation refusals raise
  `Pain001GenerationRefusedException` with typed `RowError` and scheme
  findings on `Response`, while other non-2xx statuses raise
  `Pain001ApiException` whose `Message` never echoes payment data.
- Invalid UTF-8 or HTML proxy error bodies decode safely as string
  `JsonElement` values rather than throwing inside `System.Text.Json`.
- Opt-in `RetryPolicy` retries `GET` calls only (`HealthAsync`,
  `FacesAsync`, raw `GET`) and never resends `POST` requests.

## From NSwag or OpenAPI Generator C# clients

Generated C# clients from `conformance/openapi.json` typically pull in
third-party runtime packages (`Newtonsoft.Json`, `RestSharp`, `Polly`,
or annotation packages), generate mutable nullable classes, and treat
HTTP 422 generation refusals as raw string exception bodies.

| Concern | Generated OpenAPI client | `Pain001.Sdk` |
| :--- | :--- | :--- |
| Runtime dependencies | Often `Newtonsoft.Json` / `RestSharp` | Zero (BCL `HttpClient` and `System.Text.Json` only) |
| Response types | Mutable generated classes | Immutable C# records with XML docs |
| Refused generation (HTTP 422) | Untyped body on `ApiException` | `Pain001GenerationRefusedException.Response` |
| Conformance kit in CI | Not executed against `conformance/cases.json` | Every case in `conformance/cases.json` verified in CI |
| Arbitrary endpoint fallback | Requires regenerating client | `client.RequestAsync(method, path, body, ct)` |

To migrate:

1. Replace the generated client package with
   `dotnet add package Pain001.Sdk --version 0.0.98`.
2. Register or construct `Pain001Client` with `Pain001ClientOptions`.
3. Replace generated methods with `HealthAsync`, `ValidateAsync`,
   `GenerateAsync`, `CheckAsync`, `FacesAsync`, `ProjectFaceAsync`, or
   `RequestAsync`.
4. Catch `Pain001GenerationRefusedException` before
   `Pain001ApiException`.

## Upgrading between `0.0.x` releases

`Pain001.Sdk` versions move in `0.0.1` steps in lockstep with the
`pain001` suite. CI runs `Microsoft.DotNet.ApiCompat` package validation
against the previous published NuGet package (`scripts/api-compat.sh`)
on every change. No breaking change has been made to the public API
between `0.0.88` and `0.0.98`.
