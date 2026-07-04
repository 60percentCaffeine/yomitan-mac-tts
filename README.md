# Yomitan Mac TTS Server

A small Flask server that generates Mandarin Chinese audio with macOS text-to-speech and serves it to [Yomitan](https://yomitan.wiki/) as MP3.

The server currently uses the macOS voice configured in `server.py` (`Han (Premium)` by default). You can change the `voice` variable to any installed macOS voice.

## Requirements

- macOS
- Python 3.9+
- Poetry
- ffmpeg (`brew install ffmpeg`)
- A Chinese macOS voice installed, such as `Han (Premium)` or `Tingting`

Check installed voices with:

```bash
say -v '?'
```

## Installation

```bash
poetry install
```

## Starting the server

Choose one of the following:

```bash
# Using Poetry directly
poetry run python server.py

# Using the helper script
./start_server.sh

# Using the project script entry point
poetry run yomitan-tts
```

The server listens on:

```text
http://localhost:8770
```

## Yomitan setup

Add a custom audio source in Yomitan that points to the inline playback endpoint:

```text
http://localhost:8770/play?term={term}&reading={reading}
```

Use the download endpoint if you want the browser/client to receive the file as an attachment instead:

```text
http://localhost:8770/?term={term}&reading={reading}
```

## API

### `GET /play`

Generate MP3 audio and serve it inline for browser or Yomitan playback.

Query parameters:

- `term` (required): Chinese text to speak
- `reading` (optional): Pinyin reading; accepted for compatibility but not used by the server

Example:

```bash
open "http://localhost:8770/play?term=你好&reading=nǐhǎo"
```

### `GET /`

Generate MP3 audio and serve it as a download attachment.

Query parameters:

- `term` (required): Chinese text to speak
- `reading` (optional): Pinyin reading; accepted for compatibility but not used by the server

Example:

```bash
curl "http://localhost:8770/?term=读&reading=dú" --output audio.mp3
afplay audio.mp3
```

### `GET /health`

Health check endpoint.

Example response:

```json
{"status":"ok","voice":"Han (Premium)"}
```

## Local testing

A browser test page is included at `test.html`.

1. Start the server with `./start_server.sh`.
2. Open `test.html` in your browser.
3. Enter Chinese text and click either playback or download.

You can also test from the command line:

```bash
curl "http://localhost:8770/health"
curl "http://localhost:8770/?term=你好" --output nihao.mp3
```

## Implementation notes

- macOS `say` generates temporary AIFF audio.
- `ffmpeg` converts the AIFF file to MP3.
- One second of trailing silence is added to each clip.
- Temporary files are cleaned up after the response is sent.
- `/play` uses inline content disposition for direct playback.
- `/` uses attachment content disposition for downloads.

## Troubleshooting

- If audio generation fails, verify the configured voice exists with `say -v '?'`.
- If MP3 conversion fails, verify `ffmpeg` is installed and available on `PATH`.
- If Yomitan cannot reach the server, confirm it is running at `http://localhost:8770` and that no other process is using port `8770`.
