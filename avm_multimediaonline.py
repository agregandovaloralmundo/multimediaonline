import os
import re
import time
import urllib.parse
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
DOWNLOAD_DIR = BASE_DIR / "descargas_videos"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

ANSI_ESCAPE_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")


def limpiar_texto_error(texto: str) -> str:
    if not texto:
        return "No se pudo completar la descarga del video."
    limpio = ANSI_ESCAPE_RE.sub("", str(texto))
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio or "No se pudo completar la descarga del video."


def construir_ydl_opts(modo_flexible: bool = False) -> dict:
    outtmpl = str(DOWNLOAD_DIR / "%(title).120s [%(id)s].%(ext)s")
    opts = {
        "outtmpl": outtmpl,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "retries": 3,
        "fragment_retries": 3,
    }
    if modo_flexible:
        opts["format"] = "best/bestvideo+bestaudio"
    else:
        opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
    return opts


def ejecutar_yt_dlp(url: str, modo_flexible: bool = False) -> tuple[bool, str, str]:
    opts = construir_ydl_opts(modo_flexible=modo_flexible)
    antes = {p.name for p in DOWNLOAD_DIR.iterdir() if p.is_file()}

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if not info:
                return False, "", "No se pudo obtener información del video."

            candidatos = []
            if isinstance(info, dict):
                if "requested_downloads" in info and isinstance(info["requested_downloads"], list):
                    for item in info["requested_downloads"]:
                        fp = item.get("filepath")
                        if fp:
                            candidatos.append(Path(fp))
                if info.get("_filename"):
                    candidatos.append(Path(info["_filename"]))

            for c in candidatos:
                if c.exists() and c.is_file():
                    return True, c.name, ""

            despues = [
                p for p in DOWNLOAD_DIR.iterdir()
                if p.is_file() and p.name not in antes and not p.name.endswith(".part")
            ]
            if despues:
                despues.sort(key=lambda p: p.stat().st_mtime, reverse=True)
                return True, despues[0].name, ""

            return False, "", "El archivo de video no se encontró tras finalizar el proceso."

    except Exception as ex:
        msg = limpiar_texto_error(str(ex))
        return False, "", msg


@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({"status": "ok", "service": "AVM_MultimediaOnline"}), 200


@app.route("/download", methods=["POST"])
def download_video():
    data = request.get_json(silent=True) or {}
    raw_url = str(data.get("url") or "").strip()

    if not raw_url:
        return jsonify({"success": False, "error": "Debe enviar un enlace válido de YouTube."}), 400

    ok, filename, err = ejecutar_yt_dlp(raw_url, modo_flexible=False)

    if not ok and ("403" in err or "Forbidden" in err or "unable to download" in err.lower()):
        time.sleep(1)
        ok, filename, err = ejecutar_yt_dlp(raw_url, modo_flexible=True)

    if ok and filename:
        return jsonify({
            "success": True,
            "filename": filename,
            "download_url": f"http://127.0.0.1:5000/get_file/{urllib.parse.quote(filename)}"
        }), 200

    return jsonify({
        "success": False,
        "error": f"No se pudo descargar desde este equipo: {err}"
    }), 400


@app.route("/get_file/<path:filename>", methods=["GET"])
def get_file(filename):
    safe_path = (DOWNLOAD_DIR / filename).resolve()
    if not str(safe_path).startswith(str(DOWNLOAD_DIR.resolve())) or not safe_path.exists():
        return jsonify({"error": "Archivo no encontrado."}), 404
    return send_from_directory(DOWNLOAD_DIR, safe_path.name, as_attachment=True)


if __name__ == "__main__":
    print("==========================================================")
    print(" AVM_MultimediaOnline ACTIVO EN http://127.0.0.1:5000")
    print(" No cierres esta ventana mientras descargues.")
    print("==========================================================")
    app.run(host="127.0.0.1", port=5000, debug=False)