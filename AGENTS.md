# ovos-media-provider-local

An OVOS media provider plugin (`opm.media.provider`, name `local`) that searches audio and video
files on disk for the OCP pipeline.

## Map

| File | Content |
|---|---|
| `ovos_media_provider_local/__init__.py` | `LocalMediaProvider`, the score functions, the config keys |
| `ovos_media_provider_local/indexer.py` | extensions, default directories, tag reading, mtime index |
| `ovos_media_provider_local/version.py` | the version, written by the release workflow |
| `test/conftest.py` | a small library of real files, with tagged MP3 files made by `ffmpeg` |
| `test/test_indexer.py` | scan and index tests |
| `test/test_provider.py` | search, score and filter tests |
| `docs/` | user documentation and `docs/check_examples.py`, which compares it with the source |

## Setup, test and lint

Run the tests as `.github/workflows/build_tests.yml` and `coverage.yml` do, with `ffmpeg` on `PATH`:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test/ -v
```

Without `ffmpeg`, pytest skips the tests that need a tagged MP3.

Run the ruff release that `lint.yml` of `OpenVoiceOS/gh-automations` pins in `RUFF`, and the
documentation check:

```bash
uvx ruff@0.15.22 check .
python3 docs/check_examples.py
```

## Rules

- Do not edit `version.py`. `release_workflow.yml` sets it after a merge to `dev`.
- The Lint job fails on an `actionlint` finding in a workflow file. Ruff findings are a report only.
- `license_tests.yml`, `pip_audit.yml`, `repo-health.yml` and `release-preview.yml` also check pull
  requests.
- `search()` returns an empty list when the scan fails. It does not raise.
- The scan does not raise for a missing or unreadable directory.
- A title equal to the provider name `local`, with no artist, returns nothing. A longer title that
  contains the word still matches.
- `test_the_title_and_the_artist_give_the_score` expects 0.8 or more for the correct file and less
  than 0.5 for each other file, for its sample requests.
- When you change a config key, a default, an extension or a score constant, change the docs too.
- `docs/check_examples.py` compares the config keys, the defaults of `max_results` and
  `min_confidence`, the default directories, the extensions with their media types, the score
  constants and the `search()` arguments. Compare the other items by hand.
