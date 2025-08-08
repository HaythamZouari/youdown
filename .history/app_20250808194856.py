from flask import Flask, request, send_from_directory, redirect, url_for, render_template_string
import os
import shutil
from threading import Thread
import subprocess

app = Flask(__name__)

DOWNLOAD_DIR = "yt_downloads"

HTML_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Youtube Downloader</title>
    <style>
        body { font-family: Arial; max-width: 700px; margin: auto; padding: 20px; }
        .file-list { margin-top: 30px; }
        .file-list li { margin-bottom: 6px; }
    </style>
</head>
<body>
<h2>🎧 Youtube Downloader</h2>

<form method="post" action="/">
    <label>Lien vidéo ou playlist :</label><br>
    <input type="text" name="url" style="width:100%" required><br><br>

    <label>Format :</label><br>
    <input type="radio" name="format" value="mp3" checked> MP3 (Audio)<br>
    <input type="radio" name="format" value="mp4"> MP4 (Vidéo)<br><br>

    <div id="resolutions" style="display:none;">
        <label>Résolution vidéo :</label><br>
        <select name="resolution">
            <option value="360">360p</option>
            <option value="480">480p</option>
            <option value="720">720p</option>
            <option value="1080">1080p</option>
            <option value="best">Meilleure qualité</option>
        </select><br><br>
    </div>

    <button type="submit">🚀 Lancer téléchargement</button>
</form>

<script>
const mp4Option = document.querySelector('input[value="mp4"]');
const mp3Option = document.querySelector('input[value="mp3"]');
const resolutionsDiv = document.getElementById('resolutions');

mp4Option.addEventListener('change', () => { resolutionsDiv.style.display = 'block'; });
mp3Option.addEventListener('change', () => { resolutionsDiv.style.display = 'none'; });
</script>

<div class="file-list">
    <h3>Fichiers disponibles :</h3>
    <ul>
    {% for file in files %}
        <li><a href="{{ url_for('download_file', filename=file) }}">{{ file }}</a></li>
    {% else %}
        <li>Aucun fichier téléchargé pour le moment.</li>
    {% endfor %}
    </ul>
</div>

</body>
</html>
'''

def yt_download(url, fmt, res):
    if os.path.exists(DOWNLOAD_DIR):
        shutil.rmtree(DOWNLOAD_DIR)
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    if fmt == "mp3":
        cmd = f'yt-dlp -f "bestaudio" --extract-audio --audio-format mp3 -o "{DOWNLOAD_DIR}/%(title)s.%(ext)s" "{url}"'
    else:
        if res != "best":
            ytdlp_format = f'bestvideo[ext=mp4][height<={res}]+bestaudio[ext=m4a]/best[ext=mp4][height<={res}]'
        else:
            ytdlp_format = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]'
        cmd = f'yt-dlp -f "{ytdlp_format}" -o "{DOWNLOAD_DIR}/%(title)s.%(ext)s" "{url}"'

    subprocess.run(cmd, shell=True)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        url = request.form["url"]
        fmt = request.form["format"]
        res = request.form.get("resolution", "best")

        # Lancer téléchargement en arrière-plan
        Thread(target=yt_download, args=(url, fmt, res), daemon=True).start()

        return redirect(url_for('index'))

    # Liste fichiers téléchargés
    files = []
    if os.path.exists(DOWNLOAD_DIR):
        files = sorted(os.listdir(DOWNLOAD_DIR))

    return render_template_string(HTML_PAGE, files=files)

@app.route("/downloads/<path:filename>")
def download_file(filename):
    return send_from_directory(DOWNLOAD_DIR, filename, as_attachment=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
