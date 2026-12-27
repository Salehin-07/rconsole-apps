# API reference

```python
from rconsole_apps import App, File, Response, Request, HTTPError, ManifestError, validate
```

## App

`App(name=None)`: your application. `name` defaults to `$RA_APP_NAME`.

| Attribute | Meaning |
| --- | --- |
| `app.name` | The app's name. |
| `app.prefix` | Where the app is mounted, e.g. `/notes`; empty when run alone. |
| `app.root` | The folder of your code. Replaced on every update: do not write here. |
| `app.data_dir` | The folder for your files. Kept across updates and included in backups. |
| `app.lock` | A re-entrant lock shared with `save()`. |

### Routes

`@app.route(path, methods=("GET",), csrf=True)`: call the function for matching requests.

- `<name>` in the path matches one segment and is passed as `name=`.
- `<path:name>` matches the rest, slashes included.
- `HEAD` requests use the `GET` route.
- The first matching route wins. No match gives 404; wrong method gives 405.
- `csrf=True` refuses `POST`, `PUT`, `PATCH` and `DELETE` coming from another website. Set `csrf=False`
  for a webhook, and then check a secret yourself.

`@app.get(path)` and `@app.post(path)` are short forms; both accept `csrf=`.

`app.static(url, folder)`: serve every file of `folder` (relative to your code) under `url`.

A route may return:

| Value | Sent as |
| --- | --- |
| `str` | HTML, status 200 |
| `bytes` | the same bytes, labelled HTML (use `Response` to set the type) |
| `dict`, `list` | JSON |
| `None` | 204, no content |
| `Response` | exactly what you set |
| `File` | the file |

An exception becomes a 500 and its traceback goes to the log.

### Commands

`@app.command(name=None, help="")`: a console command. `name` defaults to the function's name. The function
gets the list of arguments. Return nothing or `0` for success, another number as the exit code, or a string
to print. Each use is a new process.

### Background jobs

`@app.background(every)`: run now, then every `every` seconds, on its own thread, while the app is serving.
Not run for commands.

### Storage

| Method | What it does |
| --- | --- |
| `app.path(*parts)` | A path inside `data_dir`. Anything that climbs out raises a 404. |
| `app.load(key, default=None)` | Read `<key>.json`; `default` if missing or damaged. |
| `app.save(key, value)` | Write `<key>.json` in one step, so a crash cannot leave half a file. |
| `app.escape(text)` | Make text safe to put in HTML. |

`app.lock` protects threads of one process. A command is a separate process, so two writers at the very
same moment can still overwrite each other; use `sqlite3` if that matters.

### Running

`app.run(argv=None)`: the last line of your program.

- `--command NAME ARGS...`: runs that command and exits.
- `--port N`: serves on that port. Otherwise `$RA_APP_PORT`, `$PORT`, then 8000. It listens on
  `127.0.0.1` only.
- With no routes it just keeps the background jobs running.

`app.server(port, host="127.0.0.1")` returns the HTTP server without starting it, and `app.handle(req)`
routes one request; both are useful in tests.

## Request

| Member | Meaning |
| --- | --- |
| `req.method` | `"GET"`, `"POST"`, ... |
| `req.path` | Path inside the app, decoded, e.g. `/items/3`. |
| `req.query` | Query values as a `dict` (the last one wins). |
| `req.headers` | The request headers. |
| `req.length` | Size of the body in bytes. |
| `req.prefix` | Where the app is mounted. |
| `req.url(path="")` | Address inside the app: `req.url("add")` is `/notes/add`. |
| `req.body()` | The body as bytes, at most 8 MB. |
| `req.json()` | The body parsed as JSON; 400 if it is not JSON. |
| `req.save_to(path, max_bytes=512 MB)` | Stream the body into a file; returns the size, 413 if too big. |

The body can be read once.

## Response

`Response(body=b"", status=200, content_type="text/html; charset=utf-8", headers=None)`

```python
return Response("plain", content_type="text/plain")
return Response(status=303, headers={"Location": req.url("done")})
```

## File

`File(path, content_type=None, download_as=None)`: send a file. The type is guessed from the name.
`download_as="report.pdf"` makes the browser save it. `Range` requests work, so video and audio can seek.
A missing file gives 404. A repo-storage placeholder in the data folder is fetched first (see `lazy_data`).

`is_placeholder(path)` tells whether a data file is still in repo storage.

## HTTPError

`raise HTTPError(403, "not yours")`: answer with that status and message.

## validate

`validate(data, repo=None)` checks a parsed `metadata.json` and returns a cleaned copy, or raises
`ManifestError`.

## Environment inside Rconsole

| Variable | Meaning |
| --- | --- |
| `RA_APP_NAME` | App name. |
| `RA_APP_DATA` | Data folder. |
| `RA_APP_WORKSPACE` | The folder the file manager shows (Rconsole 1.10.0 or newer). Unset on older builds and when run locally, so fall back to `app.data_dir`. |
| `RA_APP_PREFIX` | `/<name>` for a web app. |
| `RA_APP_PORT`, `PORT` | Port to listen on (web apps). |
| `HOST` | `127.0.0.1` (web apps). |

The console's own `RCONSOLE_*` settings and secrets are removed.

## Command line

| Command | What it does |
| --- | --- |
| `ra new <name>` | Create `ra-app-<name>/`. |
| `ra check [folder]` | Validate the metadata and that the entry file exists. |

`python -m rconsole_apps ...` does the same.
