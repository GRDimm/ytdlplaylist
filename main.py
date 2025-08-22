import json
import subprocess
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

class PlaylistDownloader:
    def __init__(self, db_path):
        self.db_path = db_path
        self.main_path = "./songs/"

    def load_playlists(self):
        try:
            with open(self.db_path, 'r') as file:
                return json.load(file)
        except FileNotFoundError:
            return []

    def command(self, playlist_id):
        return f'yt-dlp -f "bestaudio" --extract-audio --audio-format mp3 --embed-thumbnail --add-metadata --ignore-errors --download-archive downloaded.txt "https://www.youtube.com/playlist?list={playlist_id}"'

    def download(self):
        commands = [(f"{self.main_path}{playlist['name']}/", self.command(playlist['id'])) for playlist in self.load_playlists()]
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(self.run_in_dir, d, c) for d, c in commands]
            for f in as_completed(futures):
                f.result()

    def run_in_dir(self, directory, command):
        if not os.path.isdir(directory):
            os.makedirs(directory, exist_ok=True)
        result = subprocess.run(command, cwd=directory, shell=True, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f"[{directory}] {command}\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}", flush=True)

if __name__ == "__main__":
    db_path = 'db.json'
    downloader = PlaylistDownloader(db_path)
    downloader.download()
