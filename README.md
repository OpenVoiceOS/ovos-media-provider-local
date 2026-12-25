# ovos-media-provider-local
<!-- agent-hint
covers: what the plugin does, install, configuration keys and defaults
source: ovos_media_provider_local/__init__.py, ovos_media_provider_local/indexer.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) media provider plugin finds your audio and video
files for the OCP pipeline. It searches directories on the machine and returns the files that match
the request. The player (`ovos-audio` or `ovos-media`) plays them. Video files need a player with
the OCP API: `ovos-media`, or `ovos-audio` with the `ovos_plugin_common_play` package. Without that
API, the pipeline drops the video results. The plugin replaces the skill
[`ovos-skill-local-media`](https://github.com/OpenVoiceOS/ovos-skill-local-media).

## Install

```bash
uv pip install --prerelease=allow ovos-media-provider-local "ovos-ocp-pipeline-plugin>=1.5.0a1"
```

Run this command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS. The command
allows prereleases because each release of this plugin is a prerelease. This documentation is for
release 1.5.0a1 or later of the OCP pipeline. No stable release of the pipeline loads media
providers.

Then ask OpenVoiceOS to play a title or an artist from your files, for example "play wonderwall".

## Configuration

The plugin needs no configuration. By default it searches your music and videos directories. To set
other values, add the `local` block to `mycroft.conf`:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "local": {
          "paths": ["~/Music", "~/Videos", "/mnt/media"],
          "max_results": 10,
          "min_confidence": 0.3
        }
      }
    }
  }
}
```

| Key | Default | Effect |
|---|---|---|
| `paths` | the music and videos directories | The directories to search, with all the directories below them. |
| `max_results` | `10` | The largest number of files that one search returns. |
| `min_confidence` | `0.3` | The lowest score, from 0.0 to 1.0, that a returned file can have. |
| `enabled` | `true` | With `false`, the pipeline does not load the plugin. |

The default music directory is the value of the environment variable `XDG_MUSIC_DIR`, or `~/Music`.
The default videos directory is the value of `XDG_VIDEOS_DIR`, or `~/Videos`.

Give `paths` as a JSON list, also for one directory. The plugin does not check the type. It reads a
single string one character at a time, and then `/` can become a searched directory.

The pipeline can also read a top-level `media_providers` block. It does so only when the
`ovos-ocp-pipeline-plugin` block has no `media_providers` key.

## Documentation

| Page | What you get there |
|---|---|
| [The library](docs/library.md) | Which files the plugin indexes, how it reads tags, and when it scans |
| [Search and results](docs/search.md) | Which requests reach the plugin, how it scores files, and use from Python |
| [Music and radio, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/skill-examples-media/) | Local media next to the other media providers |

## Related projects

- [mediavocab](https://github.com/TigreGotico/mediavocab): the `Signals`, `Work` and `Release` types
- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager): the `MediaProvider` base class and the `opm.media.provider` plugin type
- [ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin): the pipeline that loads the plugin

## License

Apache-2.0. See [LICENSE](LICENSE).
