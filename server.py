#!/usr/bin/env python3
"""
Yomitan Mac TTS Server
A simple web server that uses Mac OS built-in TTS (Tingting voice) to generate Mandarin audio.
"""

from flask import Flask, request, send_file, jsonify
import subprocess
import tempfile
import os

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
    # Create a temporary file for the audio output
    temp_file = tempfile.NamedTemporaryFile(suffix='.m4a', delete=False)
    temp_file.close()

    try:
        # Use Mac OS 'say' command with Tingting voice to generate M4A directly
        subprocess.run(
            ['say', '-v', 'Tingting', '-o', temp_file.name, term],
            check=True,
            capture_output=True
        )

        # Send the audio file to the client
        if as_attachment:
            response = send_file(
                temp_file.name,
                mimetype='audio/mp4',
                as_attachment=True,
                download_name=f'{term}.m4a'
            )
        else:
            response = send_file(
                temp_file.name,
                mimetype='audio/mp4',
                as_attachment=False
            )

        # Schedule file deletion after sending
        @response.call_on_close
        def cleanup():
            try:
                os.unlink(temp_file.name)
            except:
                pass

        return response

    except subprocess.CalledProcessError as e:
        # Clean up temp file on error
        try:
            os.unlink(temp_file.name)
        except:
            pass
        return jsonify({'error': 'TTS generation failed', 'details': str(e)}), 500
    except Exception as e:
        # Clean up temp file on error
        try:
            os.unlink(temp_file.name)
        except:
            pass
        return jsonify({'error': 'Internal server error', 'details': str(e)}), 500

@app.route('/', methods=['GET'])
def text_to_speech():
    """
    Generate audio using Mac OS TTS with Tingting voice (download).

    Query parameters:
        term: The Chinese character(s) to pronounce (required)
        reading: The pinyin reading (optional, for reference)

    Returns:
        Audio file (AIFF format) as attachment for download
    """
    term = request.args.get('term')
    if not term:
        return jsonify({'error': 'Missing required parameter: term'}), 400

    return generate_audio(term, as_attachment=True)

@app.route('/play', methods=['GET'])
def play_audio():
    """
    Generate audio using Mac OS TTS with Tingting voice (inline playback).

    Query parameters:
        term: The Chinese character(s) to pronounce (required)
        reading: The pinyin reading (optional, for reference)

    Returns:
        Audio file (AIFF format) for inline playback in browser
    """
    term = request.args.get('term')
    if not term:
        return jsonify({'error': 'Missing required parameter: term'}), 400

    return generate_audio(term, as_attachment=False)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'ok', 'voice': 'Tingting'})

def main():
    """Main entry point for the server."""
    print("Starting Yomitan Mac TTS Server on http://localhost:8770")
    print("Example: http://localhost:8770/?term=读&reading=dú")
    app.run(host='0.0.0.0', port=8770, debug=False)

if __name__ == '__main__':
    main()
