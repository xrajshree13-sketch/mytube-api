from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp
import requests

app = Flask(__name__)
CORS(app)

@app.route("/stream", methods=["GET"])
def get_stream():
    video_id = request.args.get("id")
    if not video_id:
        return jsonify({"error": "Video ID missing"}), 400

    yt_url = f"https://www.youtube.com/watch?v={video_id}"

    # 1. Try Cobalt API first (bypasses Render IP block)
    try:
        r = requests.post(
            "https://api.cobalt.tools/",
            json={"url": yt_url, "videoQuality": "720"},
            headers={"Accept": "application/json", "Content-Type": "application/json"},
            timeout=10
        )
        data = r.json()
        if data.get("url"):
            return jsonify({"title": "Video", "stream_url": data["url"]})
    except Exception:
        pass

    # 2. Fallback to yt-dlp
    ydl_opts = {
        "format": "best[ext=mp4]/best",
        "quiet": True,
        "no_warnings": True,
        "extractor_args": {"youtube": {"player_client": ["android", "tv"]}}
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(yt_url, download=False)
            return jsonify({
                "title": info.get("title"),
                "stream_url": info.get("url")
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
