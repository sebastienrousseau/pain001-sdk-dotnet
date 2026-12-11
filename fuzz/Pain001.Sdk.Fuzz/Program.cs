// SPDX-License-Identifier: Apache-2.0 OR MIT
//
// Zero-dependency fuzz and corpus-replay harness for Pain001.Sdk response
// and problem-details decoding:
//
//   dotnet run --project fuzz/Pain001.Sdk.Fuzz -- --replay fuzz/corpus
//   dotnet run --project fuzz/Pain001.Sdk.Fuzz -- --mutate fuzz/corpus 5

using System.Globalization;
using System.Net;
using System.Text.Json;
using Pain001.Sdk;

if (args.Length == 2 && args[0] == "--replay")
{
    int count = await FuzzRunner.ReplayDirectoryAsync(args[1]).ConfigureAwait(false);
    Console.WriteLine($"fuzz-replay: replayed {count} corpus inputs cleanly");
    return 0;
}

if (args.Length >= 2 && args[0] == "--mutate")
{
    int seconds = args.Length >= 3 ? int.Parse(args[2], CultureInfo.InvariantCulture) : 5;
    int runs = await FuzzRunner.MutateAsync(args[1], seconds).ConfigureAwait(false);
    Console.WriteLine($"fuzz-mutate: executed {runs} mutated inputs cleanly");
    return 0;
}

foreach (string arg in args)
{
    if (Directory.Exists(arg))
    {
        await FuzzRunner.ReplayDirectoryAsync(arg).ConfigureAwait(false);
    }
    else if (File.Exists(arg))
    {
        await FuzzRunner.TestOneInputAsync(await File.ReadAllBytesAsync(arg).ConfigureAwait(false)).ConfigureAwait(false);
    }
}

return 0;

internal static class FuzzRunner
{
    private static readonly int[] Statuses = [200, 201, 400, 401, 404, 422, 500, 503];

    internal static async Task<int> ReplayDirectoryAsync(string directory)
    {
        int count = 0;
        foreach (string file in Directory.EnumerateFiles(directory))
        {
            byte[] bytes = await File.ReadAllBytesAsync(file).ConfigureAwait(false);
            await TestOneInputAsync(bytes).ConfigureAwait(false);
            count++;
        }

        if (count == 0)
        {
            throw new InvalidOperationException($"Corpus directory '{directory}' contains zero files.");
        }

        return count;
    }

    internal static async Task<int> MutateAsync(string directory, int seconds)
    {
        List<byte[]> seeds = [];
        foreach (string file in Directory.EnumerateFiles(directory))
        {
            seeds.Add(await File.ReadAllBytesAsync(file).ConfigureAwait(false));
        }

        if (seeds.Count == 0)
        {
            seeds.Add("{}"u8.ToArray());
        }

        Random rng = new(20261211);
        DateTimeOffset stop = DateTimeOffset.UtcNow.AddSeconds(Math.Max(1, seconds));
        int runs = 0;
        while (DateTimeOffset.UtcNow < stop)
        {
            byte[] mutated = MutateOne(seeds[runs % seeds.Count], rng);
            await TestOneInputAsync(mutated).ConfigureAwait(false);
            runs++;
        }

        return runs;
    }

    internal static async Task TestOneInputAsync(byte[] input)
    {
        int status = input.Length == 0 ? 200 : Statuses[input[0] % Statuses.Length];
        byte[] body = input.Length <= 1 ? input : input[1..];
        using FuzzHandler handler = new(status, body);
        using HttpClient http = new(handler);
        Pain001ClientOptions options = new() { BaseAddress = new Uri("http://127.0.0.1:8000") };
        using Pain001Client client = new(http, options);
        await RunCallsAsync(client).ConfigureAwait(false);
    }

    private static async Task RunCallsAsync(Pain001Client client)
    {
        await SafeCallAsync(() => client.HealthAsync()).ConfigureAwait(false);
        await SafeCallAsync(() => client.ValidateAsync("a,b", "p.csv", MessageTypes.Pain001V09)).ConfigureAwait(false);
        await SafeCallAsync(() => client.GenerateAsync("a,b", "p.csv", MessageTypes.Pain001V09)).ConfigureAwait(false);
        await SafeCallAsync(() => client.CheckAsync("<Document/>", MessageTypes.Pain001V09)).ConfigureAwait(false);
        await SafeCallAsync(() => client.FacesAsync()).ConfigureAwait(false);
        await SafeCallAsync(() => client.ProjectFaceAsync("berlin_group", "<Document/>")).ConfigureAwait(false);
        Pain001RawResponse raw = await client.RequestAsync("GET", "/api/v1/health").ConfigureAwait(false);
        _ = raw.StatusCode;
    }

    private static async Task SafeCallAsync(Func<Task> action)
    {
        try
        {
            await action().ConfigureAwait(false);
        }
        catch (Pain001ApiException ex)
        {
            VerifySafeMessage(ex.Message);
        }
        catch (Pain001NoDocumentException ex)
        {
            VerifySafeMessage(ex.Message);
        }
        catch (JsonException)
        {
            // Documented when a 2xx body does not match the typed schema.
        }
    }

    private static void VerifySafeMessage(string message)
    {
        if (message.Contains("SENTINEL_SECRET", StringComparison.Ordinal))
        {
            throw new InvalidOperationException("Exception message echoed untrusted payload bytes.");
        }
    }

    private static byte[] MutateOne(byte[] seed, Random rng)
    {
        byte[] next = new byte[Math.Max(1, seed.Length)];
        Array.Copy(seed, next, Math.Min(seed.Length, next.Length));
        int flips = rng.Next(1, 5);
        for (int i = 0; i < flips; i++)
        {
            next[rng.Next(next.Length)] ^= (byte)rng.Next(1, 256);
        }

        return next;
    }
}

internal sealed class FuzzHandler(int statusCode, byte[] payload) : HttpMessageHandler
{
    protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
    {
        await Task.CompletedTask.ConfigureAwait(false);
        return CreateResponse(statusCode, payload);
    }

    // Ownership transfers directly to HttpClient, which disposes the response.
    private static HttpResponseMessage CreateResponse(int code, byte[] body) =>
        new((HttpStatusCode)code)
        {
            Content = new ByteArrayContent(body),
        };
}
