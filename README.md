# rconsole-apps

Build **ra-apps**: apps for [Rconsole](https://github.com/Salehin-07/rconsole-ark) 1.10.0-alpha or newer.

An app can add a web page to your console, new terminal commands, or a job that runs in the background.
The library uses only the Python standard library, and Rconsole ships it, so people who install your app
need nothing else.

**Version 1.0.0-alpha1.** It works and is tested; the API may still change before 1.0.0.

## Quick start

```bash
pip install git+https://github.com/Salehin-07/rconsole-apps@v1.0.0-alpha1
ra new notes            # creates ra-app-notes/ with metadata.json and main.py
cd ra-app-notes
ra check                # checks metadata.json
python main.py          # http://127.0.0.1:8000/
```

Push the folder to a public GitHub repository called `ra-app-notes` and give it the topic `rconsole-app`
(that lists it in the app store). Then in Rconsole:

```bash
app install your-github-name/notes
```

## A complete app in a few lines

```python
from rconsole_apps import App

app = App("notes")

@app.get("/")
def home(req):
    items = "".join(f"<li>{app.escape(n)}</li>" for n in app.load("notes", []))
    return f"<ul>{items}</ul>"

@app.command("note", help="save a note")
def note(args):
    with app.lock:
        app.save("notes", app.load("notes", []) + [" ".join(args)])
    return "saved"

app.run()
```

In the console, `note buy milk` saves a note and `/notes/` shows it.

## Documentation

| Page | What is in it |
| --- | --- |
| [Guide](docs/guide.md) | Build an app step by step: page, form, upload, command, background job. |
| [API reference](docs/api.md) | Every class, method and argument. |
| [metadata.json](docs/metadata.md) | Required and optional keys, logo and links. |
| [Publishing](docs/publishing.md) | The store, installing, updating, safety and limits. |

A working example is in [examples/hello](examples/hello).
