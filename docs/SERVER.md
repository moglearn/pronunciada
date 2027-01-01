# Local HTTP server

> **Development server.** `pronunciada serve` has no authentication, no TLS and no rate
> limiting. It binds to `127.0.0.1` by default; do not bind it to a public interface or expose
> it to a network you do not trust. Put a real web server / gateway with authentication in
> front of it if other machines need it.

Standard library only (`http.server`), no extra dependency.

```
pronunciada serve [--host 127.0.0.1] [--port 8765] [--azure-compat] [--max-mb 20] [--threads N]
pronunciada serving on http://127.0.0.1:8765 (POST /v1/score, Azure-format path enabled); Ctrl-C to stop
```

Requests are scored one at a time (a lock around the model), one `Scorer` is kept per
language after its first request, and request bodies above `--max-mb` (default 20 MB) get 413.

## Endpoints

| method, path | |
|---|---|
| `GET /healthz` | `{"status": "ok", "version": "2.1.1", "azure_compat": true}` |
| `GET /v1/languages` | `{"languages": [...]}` as `pronunciada langs --json` |
| `POST /v1/score` | score one recording → the `pronunciada check --json` document |
| `POST /speech/recognition/{conversation,interactive,dictation}/cognitiveservices/v1` | only with `--azure-compat`: Azure-shaped result ([AZURE_COMPAT.md](AZURE_COMPAT.md)) |

`POST /v1/score` takes the audio either as the raw body (any `Content-Type` except form
encodings) or as `multipart/form-data` with a file field `audio`. Fields, as query parameters
or form fields:

| field | default | |
|---|---|---|
| `text` | required | the expected text |
| `lang` | `en` | code or alias; a locale such as `en-US` or `es-ES` falls back to its language, `zh-HK` (Cantonese) is refused with 400; `ipa` when `text` is the pronunciation in IPA ([LANGUAGES.md](LANGUAGES.md)) |
| `strictness` | 0.5 | 0 … 1 |

Audio: anything libsndfile reads (WAV, FLAC, OGG), any sample rate, mono or stereo.

The server sends no CORS headers, so a web page on another address cannot call it straight from the browser. Call it from
your own backend, or put a proxy in front of it that adds them.

## Examples

```
$ curl -s localhost:8765/healthz
{"status": "ok", "version": "2.1.1", "azure_compat": true}

$ curl -s -X POST "http://127.0.0.1:8765/v1/score?text=It%20was%20a%20beautiful%20day%20for%20a%20float&lang=en" \
       -H "Content-Type: audio/wav" --data-binary @clip.wav
{"lang": "en", "text": "It was a beautiful day for a float", "prob": 0.758..., "words": [...], ...}

$ curl -s -F audio=@clip.wav --form-string "text=It was a beautiful night for a float" \
       --form-string lang=en http://127.0.0.1:8765/v1/score
{..., "prob": 0.421..., "words": [..., {"text": "night", "prob": 0.003..., ...}, ...], ...}

$ curl -s -X POST "http://127.0.0.1:8765/v1/score?lang=en" -H "Content-Type: audio/wav" --data-binary @clip.wav
{"error": "text is required"}                                   (HTTP 400)
```

## Errors

Always JSON `{"error": "..."}`:

| status | when |
|---|---|
| 400 | missing text, unsupported language, strictness outside 0–1, audio that cannot be decoded, bad Azure header |
| 404 | unknown path (the Azure path without `--azure-compat`) |
| 405 | wrong method |
| 411 | POST without `Content-Length` or chunked encoding |
| 413 | body larger than `--max-mb` |
| 422 | the scorer rejected the input (for example no scorable sounds in the text) |
| 501 | the language's optional extra is not installed (`pip install 'pronunciada[zh]'`) |
| 500 | anything else (the message names only the exception type) |

The access log on stderr has the request line only; request headers (where an Azure client
puts its subscription key) and bodies are never logged.

## Embedding

```python
from pronunciada.server import make_server
srv = make_server("127.0.0.1", 0, azure_compat=True)     # port 0: pick a free port
port = srv.server_address[1]
# threading.Thread(target=srv.serve_forever, daemon=True).start(); ...; srv.shutdown()
```

This is how `tests/test_entrypoints.py` runs it.

## Offline machines and containers

The installation holds everything, the speech model included. Nothing is downloaded at run time, and the server
works without a network and on a read-only file system.

- **Errors:** a request that fails inside the server gets a short JSON error; the cause and a
  traceback go to the server's own output.
- **Slow clients:** a connection that sends nothing for 60 seconds is closed.

## Container image

Each release from 1.4.0 on is also published as an image of this server with all
languages, for linux/amd64 and linux/arm64. It needs no network access.

```
docker run --rm -p 127.0.0.1:8765:8765 ghcr.io/moglearn/pronunciada
curl localhost:8765/healthz
```

Arguments after the image name replace `serve --host 0.0.0.0 --port 8765`, so
`... ghcr.io/moglearn/pronunciada serve --host 0.0.0.0 --azure-compat` adds the Azure path. The
server runs as an unprivileged user and works on a read-only file system (`--read-only --tmpfs /tmp`).
It is about 240 MB to download. Each language loads on its first request and stays loaded; with four
languages in use the container held about 900 MB of memory. As above, it has no authentication:
keep the port on `127.0.0.1` or behind a gateway.

To build it yourself from a checkout: `docker build -t pronunciada .`

All settings: [SETTINGS.md](SETTINGS.md).
