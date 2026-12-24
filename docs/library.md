# The library
<!-- agent-hint
covers: scanned directories, file types, tag reading, index refresh
source: ovos_media_provider_local/indexer.py
generated: no
verify: python3 docs/check_examples.py
see: search.md, ../README.md
-->

This page tells you which files the plugin indexes and when it reads them.

## Directories

The plugin searches each directory in `paths` and all the directories below it, hidden ones too.

- A `~` at the start of a path means the home directory. The plugin does not expand variables such
  as `$HOME`.
- Use absolute paths, or paths that start with `~`. The address of each result comes from the path
  that you give.
- A path in `paths` can be a symbolic link. The scan does not follow a link to a directory below it.
- The scan skips a path that is not a directory, and writes no log line.
- The scan skips a directory that it cannot list, writes a debug log line, and continues.

## File types

The plugin selects files by their extension. It does not look at the content. The case of the
letters in the extension has no effect.

| Type | Media type | Extensions |
|---|---|---|
| audio | `MUSIC` | `aac`, `ac3`, `aiff`, `alac`, `amr`, `ape`, `au`, `flac`, `m4a`, `m4b`, `m4p`, `mp2`, `mp3`, `mpc`, `oga`, `ogg`, `opus`, `wav`, `wma` |
| video | `MOVIE` | `3g2`, `3gp`, `3gpp`, `asf`, `avi`, `flv`, `m2ts`, `mkv`, `mov`, `mp4`, `mpeg`, `mpg`, `mts`, `ogm`, `ogv`, `qt`, `vob`, `webm`, `wmv` |

## Tags

The plugin reads the title, artist, album, genre and duration with
[`tinytag`](https://github.com/tinytag/tinytag).

A file without a title tag gets a title from its name. The plugin removes the extension and changes
each `_` and `.` to a space. For example, `untagged_song.wav` gets the title `untagged song`.

A file stays in the index when `tinytag` cannot read it, for example a damaged file or a format that
`tinytag` does not support. The title then comes from the name of the file.

## When the plugin scans

The plugin scans at the start of each search. It has no background thread.

The index is in memory only. The first search after a start reads the tags of all files. Each later
search walks the directories again. It reads tags only for new files and for files with a different
modification time. It removes the files that are not on disk.

The OCP pipeline waits a limited time for all media providers. The key
`intents.ovos-ocp-pipeline-plugin.max_timeout` sets this time, in seconds, and the default is 15. A
search that takes longer adds no results. This can occur in the first search of a large library.

---
[Home](index.md) · [Next →](search.md)
