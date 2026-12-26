# metadata.json

Must be at the top level of the repository, as valid JSON.

## Required

| Key | Rule |
| --- | --- |
| `name` | Matches the repository `ra-app-<name>`. `a-z`, `0-9`, `-`, 1 to 28 characters, not only digits, not a console path such as `api` or `app`. |
| `web`, `commands` or `background` | At least one: what the app does. |

## How it runs

| Key | Default | Meaning |
| --- | --- | --- |
| `entry` | `main.py` | Python file to run, inside the app. |
| `web` | `false` | `true` serves at `/<name>/`. `{"rewrite": false}` turns off the console's link rewriting. |
| `commands` | `[]` | `["note"]` or `[{"name": "note", "help": "save a note"}]`. |
| `background` | `false` | A worker with no page. |
| `requirements` | `[]` | pip packages, installed into the app's own folder on first start. pip options are refused. |
| `rconsole` | | Oldest Rconsole that can run it, e.g. `"1.10.0-alpha"`. |

## Shown in the store (all optional)

| Key | Meaning |
| --- | --- |
| `title` | Display name (60 characters). |
| `version` | Your version, e.g. `1.0.0-alpha`. |
| `description` | One or two sentences (300 characters). |
| `author` | Your name. |
| `icon` | An emoji, used when there is no logo. |
| `logo_url` | An `https://` image, or an image file in your repository such as `logo.png`. Square, about 128 px, works best. PNG, JPG, GIF, WebP, SVG or ICO. |
| `creator_link` | Your page; the author name links to it. |
| `docs_link` | Documentation. |
| `homepage` | Project website. |
| `support_link` | Where to report problems. |
| `license` | e.g. `MIT`. |
| `tags` | Up to 8 words, searchable in the store. |

Links must start with `http://` or `https://`. A wrong value makes `ra check` fail and hides the app from
the store. Other keys are ignored, so you may keep your own.

## Example

```json
{
  "name": "notes",
  "title": "Notes",
  "version": "1.0.0-alpha",
  "description": "Short notes from the terminal or the browser.",
  "author": "Your Name",
  "logo_url": "logo.png",
  "creator_link": "https://github.com/you",
  "docs_link": "https://github.com/you/ra-app-notes#readme",
  "license": "MIT",
  "tags": ["notes", "productivity"],
  "entry": "main.py",
  "web": true,
  "commands": [{"name": "note", "help": "save a note"}]
}
```
