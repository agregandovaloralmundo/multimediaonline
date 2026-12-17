import os
import uuid
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)

DOWNLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "descargas")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({"ok": True, "mensaje": "AVM_MultimediaOnline backend activo"}), 200


@app.route("/get_info", methods=["POST"])
def get_info():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not url:
        return jsonify({"error": "Falta el enlace"}), 400

    try:
        ydl_opts = {"quiet": True, "no_warnings": True, "noplaylist": True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return jsonify({
                "title": info.get("title", "Video"),
                "thumbnail": info.get("thumbnail", "")
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/download", methods=["POST"])
def download():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not url:
        return jsonify({"success": False, "error": "No se recibió un enlace válido."}), 400

    token = uuid.uuid4().hex[:8]
    salida_plantilla = os.path.join(DOWNLOAD_DIR, f"{token}_%(title)s.%(ext)s")

    ydl_opts = {
        "outtmpl": salida_plantilla,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            archivo_generado = ydl.prepare_filename(info)

            base_sin_ext, _ = os.path.splitext(archivo_generado)
            if os.path.exists(base_sin_ext + ".mp4"):
                archivo_generado = base_sin_ext + ".mp4"

            if not os.path.exists(archivo_generado):
                candidatos = [
                    f for f in os.listdir(DOWNLOAD_DIR) if f.startswith(token + "_")
                ]
                if not candidatos:
                    return jsonify({"success": False, "error": "No se generó el archivo final."}), 500
                nombre_archivo = candidatos[0]
            else:
                nombre_archivo = os.path.basename(archivo_generado)

            return jsonify({"success": True, "filename": nombre_archivo})
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"No se pudo descargar desde este equipo: {str(e)}"
        }), 500


@app.route("/get_file/<path:filename>", methods=["GET"])
def get_file(filename):
    seguro = os.path.basename(filename)
    ruta = os.path.join(DOWNLOAD_DIR, seguro)
    if not os.path.exists(ruta):
        return jsonify({"error": "Archivo no encontrado"}), 404
    return send_from_directory(DOWNLOAD_DIR, seguro, as_attachment=True)


if __name__ == "__main__":
    print("====================================================")
    print("  AVM_MultimediaOnline ACTIVO EN http://127.0.0.1:5000")
    print("  No cierres esta ventana mientras descargues.")
    print("====================================================")
    app.run(host="127.0.0.1", port=5000, debug=False)