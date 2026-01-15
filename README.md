# Yomitan Mac TTS Server

A simple web server that uses Mac OS's built-in text-to-speech (Tingting voice) to generate Mandarin Chinese audio for Yomitan.

## Requirements

- Mac OS with Tingting voice installed
- Python 3.8+
- Poetry

## Installation

1. Install dependencies:
```bash
poetry install
```

## Usage

1. Start the server (choose one method):
```bash
# Method 1: Using Poetry
poetry run python server.py

# Method 2: Using the start script
./start_server.sh

# Method 3: Using the Poetry script entry point
poetry run yomitan-tts
```

2. The server will start on `http://localhost:8770`

3. Make GET requests with the following parameters:
   - `term`: The Chinese character(s) to pronounce (required)
   - `reading`: The pinyin reading (optional, not used but can be included)

## Examples

```bash
# Download audio file
curl "http://localhost:8770/?term=读&reading=dú" --output audio.m4a

# Play the audio directly (Mac OS)
afplay audio.m4a

# Play in browser (inline, no download)
open "http://localhost:8770/play?term=你好&reading=nǐhǎo"

# Download in browser
open "http://localhost:8770/?term=你好&reading=nǐhǎo"
```

## API Endpoints

### `GET /`
Generate audio for the provided Chinese text (downloads as attachment).

**Query Parameters:**
- `term` (required): Chinese characters to speak
- `reading` (optional): Pinyin reading

**Response:** M4A audio file as attachment (triggers download)

### `GET /play`
Generate audio for the provided Chinese text (plays inline in browser).

**Query Parameters:**
- `term` (required): Chinese characters to speak
- `reading` (optional): Pinyin reading

**Response:** M4A audio file inline (plays in browser without downloading)

### `GET /health`
Health check endpoint.

**Response:** JSON with status information

## Testing

A test HTML page is included (`test.html`) that allows you to easily test both endpoints:
1. Start the server: `./start_server.sh`
2. Open `test.html` in your browser
3. Enter Chinese characters and click "Play in Browser" or "Download Audio"

## Notes

- Audio files are generated in M4A format (AAC codec)
- Generated directly using Mac OS `say` command
- Temporary files are automatically cleaned up after sending
- The Tingting voice must be available on your system (check with `say -v '?'`)
- The `/play` endpoint serves audio inline for browser playback (Content-Disposition: inline)
- The `/` endpoint serves audio as attachment for download (Content-Disposition: attachment)
