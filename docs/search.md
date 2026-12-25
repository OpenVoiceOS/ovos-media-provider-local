# Search and results
<!-- agent-hint
covers: requests from the OCP pipeline, filters, score, result fields, use from Python
source: ovos_media_provider_local/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: library.md, ../README.md
-->

This page tells you which requests reach the plugin and which files it returns.

## Requests from the OCP pipeline

The OCP pipeline loads the plugin under the name `local` and calls its `search()` method. The plugin
declares two media types, `MUSIC` and `MOVIE`. The pipeline asks it for requests of these types and
for requests with no type. The pipeline maps some of its own types to these two. For example, a
documentary request is a `MOVIE` request.

The pipeline puts the words of the request, without the play verb, in `signals.title`. For "play
wonderwall", the title is `wonderwall`. When the words name only a media type, as in "play music",
the title is empty. The pipeline does not set `signals.artist`.

The plugin returns nothing when the title is only `local` and there is no artist. The pipeline does
not call the plugin when the session has `local` in `blacklisted_skills`, or when the request names
an installed OCP skill.

A request can name only a media type that no provider serves, as in "play a podcast". From release
1.6.0a1, the pipeline does not call the plugin for such a request.

## Filters

- When `signals.medium` is `MUSIC`, the plugin returns only audio files. When it is `MOVIE`, the
  plugin returns only video files. For all other values it does not filter by type.
- The plugin drops a file when its genre tag is in `blocked_genres`. The case of the letters has no
  effect. By default the pipeline blocks the genre `adult`.

## Score

Each file gets a score from 0.0 to 1.0:

| Request | Score |
|---|---|
| A title | The highest of three matches: the title, the artist times `0.9`, or the title and the artist together in any word order. |
| An artist that is part of the artist tag | `0.2` more, at most `1.0`. A request with no title gets at least `0.5`. |
| No title and no artist | `0.5` for each file. |

The comparisons of the first row come from `mediavocab`. For example, they ignore the case of the
letters, punctuation and text in brackets. The artist test of the second row ignores only the case
of the letters. The score does not use the `lang` argument.

The plugin drops each file with a score below `min_confidence`. It sorts the others from high to
low, and files with equal scores keep the scan order. It returns at most `max_results` files.

A request with no title and no artist gives no results when `min_confidence` is above `0.5`. The
pipeline changes the score to a scale from 0 to 100. It then drops results below its own
`min_score`. The pipeline takes at most 50 results from one provider.

## Results

Each result is a `mediavocab.Release`:

| Field | Value |
|---|---|
| `uri` | `file://` and then the path, without percent-encoding |
| `match_confidence` | the score |
| `work.title` | the title tag, or the title from the file name |
| `work.media_type` | `MUSIC` or `MOVIE` |
| `work.extra["artist"]`, `work.extra["album"]` | the tags, when the file has them |
| `work.content_genres` | the genre tag, when the file has one |
| `work.runtime` | the duration in seconds, when the plugin can read it |

The path is a path on the machine that runs the pipeline. The player must be able to read that path.

## Use from Python

The constructor is `LocalMediaProvider(config=None)`, and `config` holds the keys of the `local`
block. The method is:

```text
search(signals, lang="en-us", *, supported_playback_types=None,
       blocked_genres=None, region=None, session_id=None) -> list[Release]
```

The plugin does not use `lang`, `supported_playback_types`, `region` or `session_id`. When the scan
fails, the method writes the error to the log and returns an empty list.

```python
from mediavocab import MediaType, Signals
from ovos_media_provider_local import LocalMediaProvider

provider = LocalMediaProvider({"paths": ["/srv/media"]})
for release in provider.search(Signals(medium=MediaType.MUSIC, title="wonderwall")):
    print(release.match_confidence, release.work.title, release.uri)
```

---
[← Prev](library.md) · [Home](index.md)
