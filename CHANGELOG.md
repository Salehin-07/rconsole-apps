# Changelog

## 1.0.3 — 2026-12-27

- `File` fetches repo-storage placeholders in the data folder by itself (Rconsole 1.10.2 or later).
- New `is_placeholder(path)`, for code that reads data files itself.

## 1.0.2 — 2026-12-27

- `lazy_data` in `metadata.json` (Rconsole 1.10.2).

## 1.0.1 — 2026-12-27

### Added
- `files` in `metadata.json`: `true` shares `data/` with the Rconsole file manager, or list the folders and files to share. Left out, nothing is shared. Needs Rconsole 1.10.1.

## 1.0.0 — 2026-12-26

- First final release, for Rconsole 1.10.0.
- Apps are removed with `app uninstall` (`--keep-data` keeps `RA_APP_DATA`).

## 1.0.0-alpha1 — 2026-12-26

- Documents `RA_APP_WORKSPACE`, placeholder fetching and the streaming proxy of Rconsole 1.10.0-alpha1.
- No library code changes.

## 1.0.0-alpha — 2026-12-26

First release.

- `App`: routes, static files, console commands, background jobs, JSON storage.
- `Request`, `Response`, `File` with Range requests, streamed uploads, cross-site protection.
- `metadata.json` validation, with optional logo, links, license and tags.
- `ra new` and `ra check`.
