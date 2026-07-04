#!/usr/bin/env python3
"""
Yomitan Mac TTS Server
A simple web server that uses Mac OS built-in TTS (Tingting voice) to generate Mandarin audio.
"""

from flask import Flask, request, send_file, jsonify
import subprocess
import tempfile
import os

# voice = 'Tingting'
voice = "Han (Premium)"

app = Flask(__name__)


def generate_audio(term, as_attachment=True):
    """
    Generate audio using Mac OS TTS with Tingting voice.

    Args:
        term: The Chinese character(s) to pronounce
        as_attachment: If True, download the file. If False, play inline in browser.

    Returns:
        Flask response with audio file
    """
    # Create temporary files for the audio output
    temp_aiff = tempfile.NamedTemporaryFile(suffix=".aiff", delete=False)
    temp_aiff.close()
    temp_mp3 = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
    temp_mp3.close()

    try:
        # Use Mac OS 'say' command with Tingting voice to generate AIFF
        subprocess.run(
            ["say", "-v", voice, "-o", temp_aiff.name, term],
            check=True,
            capture_output=True,
        )

        # Convert AIFF to MP3 using ffmpeg and add 1 second of silence at the end
        subprocess.run(
            [
                "ffmpeg",
                "-i",
                temp_aiff.name,
                "-af",
                "apad=pad_dur=1",
                "-codec:a",
                "libmp3lame",
                "-qscale:a",
                "2",
                temp_mp3.name,
                "-y",
            ],
            check=True,
            capture_output=True,
        )

        # Send the audio file to the client
        if as_attachment:
            response = send_file(
                temp_mp3.name,
                mimetype="audio/mpeg",
                as_attachment=True,
                download_name=f"{term}.mp3",
            )
        else:
            response = send_file(
                temp_mp3.name, mimetype="audio/mpeg", as_attachment=False
            )

        # Schedule file deletion after sending
        @response.call_on_close
        def cleanup():
            try:
                os.unlink(temp_aiff.name)
            except:
                pass
            try:
                os.unlink(temp_mp3.name)
            except:
                pass

        return response

    except subprocess.CalledProcessError as e:
        # Clean up temp files on error
        try:
            os.unlink(temp_aiff.name)
        except:
            pass
        try:
            os.unlink(temp_mp3.name)
        except:
            pass
        return jsonify({"error": "TTS generation failed", "details": str(e)}), 500
    except Exception as e:
        # Clean up temp files on error
        try:
            os.unlink(temp_aiff.name)
        except:
            pass
        try:
            os.unlink(temp_mp3.name)
        except:
            pass
        return jsonify({"error": "Internal server error", "details": str(e)}), 500


@app.route("/", methods=["GET"])
def text_to_speech():
    """
    Generate audio using Mac OS TTS with Tingting voice (download).

    Query parameters:
        term: The Chinese character(s) to pronounce (required)
        reading: The pinyin reading (optional, for reference)

    Returns:
        Audio file (AIFF format) as attachment for download
    """
    term = request.args.get("term")
    if not term:
        return jsonify({"error": "Missing required parameter: term"}), 400

    return generate_audio(term, as_attachment=True)


@app.route("/play", methods=["GET"])
def play_audio():
    """
    Generate audio using Mac OS TTS with Tingting voice (inline playback).

    Query parameters:
        term: The Chinese character(s) to pronounce (required)
        reading: The pinyin reading (optional, for reference)

    Returns:
        Audio file (AIFF format) for inline playback in browser
    """
    term = request.args.get("term")
    if not term:
        return jsonify({"error": "Missing required parameter: term"}), 400

    return generate_audio(term, as_attachment=False)


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "ok", "voice": voice})


def main():
    """Main entry point for the server."""
    print("Starting Yomitan Mac TTS Server on http://localhost:8770")
    print("Example: http://localhost:8770/?term=读&reading=dú")
    app.run(host="0.0.0.0", port=8770, debug=False)


if __name__ == "__main__":
    main()
