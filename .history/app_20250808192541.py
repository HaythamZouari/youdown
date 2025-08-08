from flask import Flask, request, send_from_directory, render_template_string
import os
import shutil
import subprocess

app = Flask(__name__)

HTML_FORM = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Téléchargeur YouTube</title>
</head>
<body style="font-family: Arial; max-width: 700px; margin: auto; padding: 20px;">
    <h2>🎧 Téléchargeur YouTube (MP3 / MP4)</h2>
    <form method="post">
        <label>Lien de la vidéo ou playlist :</label><br>
        <input type="text" name="url" style="width: 100%;" required><br><br>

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

        <button type="submit">🚀 Télécharger</button>
    </form>

    {% if files %}
        <h3>Fichiers téléchargés :</h3>
        <ul>
            {% for f in files %}
                <li><a href="{{ url_for('download_file', filename=f) }}" download>{{ f }}</a></li>
            {% endfor %}
        </ul>
    {% endif %}

    <script>
        const mp4Option = document.querySelector('input[value="mp4"]');
        const mp3Option = document.querySelector('input[value="mp3"]');
        const resolutionsDiv = document.getElementById('resolutions');

        mp4Option.addEventListener('change', () => resolutionsDiv.style.display = 'block');
        mp3Option.addEventListener('change', () => resolutionsDiv.style.display = 'none');

        // Télécharger automatiquement les fichiers un par un avec délai
        function downloadFilesSequentially(links) {
            let index = 0;
            function downloadNext() {
                if (index >= links.length) return;
                const a = document.createElement('a');
                a.href = links[index];
                a.download = '';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                index++;
                setTimeout(downloadNext, 3000); // 3 secondes d’intervalle
            }
            downloadNext();
        }

        // Récupérer les liens à télécharger et lancer l’automatique
        const fileLinks = Array.from(document.querySelectorAll('ul li a')).map(a => a.href);
        if (fileLinks.length > 0) {
            downloadFilesSequentially(fileLinks);
        }
    </script>
</body>
</html>
'''

DOWNLOAD_DIR = "yt_downloads"

@app.route("/", methods=["GET", "POST"])
def index():
    files = []
    if request.method == "POST":
        url = request.form["url"]
        fmt = request.form["format"]
        res = request.form.get("resolution", "best")

        if os.path.exists(DOWNLOAD_DIR):
            shutil.rmtree(DOWNLOAD_DIR)
        os.makedirs(DOWNLOAD_DIR, exist_ok=True)

        if fmt == "mp3":
            cmd = f'yt-dlp -f "bestaudio" --extract-audio --audio-format mp3 -o "{DOWNLOAD_DIR}/%(playlist_index)s - %(title).100s.%(ext)s" "{url}"'
        else:
            if res != "best":
                ytdlp_format = f'bestvideo[ext=mp4][height<={res}]+bestaudio[ext=m4a]/best[ext=mp4][height<={res}]'
            else:
                ytdlp_format = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]'
            cmd = f'yt-dlp -f "{ytdlp_format}" -o "{DOWNLOAD_DIR}/%(playlist_index)s - %(title).100s.%(ext)s" "{url}"'

        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            return f"<h3>Erreur lors du téléchargement :</h3><pre>{result.stderr}</pre>"

        files = os.listdir(DOWNLOAD_DIR)

    return render_template_string(HTML_FORM, files=files)

@app.route("/downloads/<path:filename>")
def download_file(filename):
    return send_from_directory(DOWNLOAD_DIR, filename, as_attachment=True)

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
