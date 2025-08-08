from flask import Flask, request, send_file, render_template_string
import os
import shutil
import subprocess

app = Flask("youdown")

HTML_FORM = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Téléchargeur YouTube</title>
</head>
<body style="font-family: Arial; max-width: 500px; margin: auto; padding: 20px;">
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

    <script>
        const mp4Option = document.querySelector('input[value="mp4"]');
        const mp3Option = document.querySelector('input[value="mp3"]');
        const resolutionsDiv = document.getElementById('resolutions');

        mp4Option.addEventListener('change', () => resolutionsDiv.style.display = 'block');
        mp3Option.addEventListener('change', () => resolutionsDiv.style.display = 'none');
    </script>
</body>
</html>
'''

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        url = request.form["url"]
        fmt = request.form["format"]
        res = request.form.get("resolution", "best")

        download_dir = "yt_downloads"
        if os.path.exists(download_dir):
            shutil.rmtree(download_dir)
        os.makedirs(download_dir, exist_ok=True)

        if fmt == "mp3":
            cmd = f'yt-dlp -f "bestaudio" --extract-audio --audio-format mp3 -o "{download_dir}/%(playlist_index)s - %(title).100s.%(ext)s" "{url}"'
        else:
            if res != "best":
                ytdlp_format = f'bestvideo[ext=mp4][height<={res}]+bestaudio[ext=m4a]/best[ext=mp4][height<={res}]'
            else:
                ytdlp_format = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]'
            cmd = f'yt-dlp -f "{ytdlp_format}" -o "{download_dir}/%(playlist_index)s - %(title).100s.%(ext)s" "{url}"'

        subprocess.run(cmd, shell=True)

        shutil.make_archive("lectures_download", "zip", download_dir)

        return send_file("lectures_download.zip", as_attachment=True)

    return render_template_string(HTML_FORM)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
