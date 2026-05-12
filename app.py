import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request, send_file, session

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

app = Flask(__name__)
# Keep SECRET_KEY in Render Environment Variables for stable sessions.
# Fallback is acceptable for local testing only.
app.secret_key = os.getenv("SECRET_KEY") or os.getenv("DEFAULT_DATA_PASSWORD") or "local-dev-secret-change-me"

DEFAULT_DATA_PASSWORD = os.getenv("DEFAULT_DATA_PASSWORD")

DATASETS = {
    "mean_price_mln": {
        "key": "mean_price_mln",
        "label": "Средняя цена, млн ₸ — 14 фев–апр 2026",
        "filename": "14feb_to_apr_2026_our_filter_date_mean_price_mln.csv",
        "title": "Средняя цена — 14 фев–апр 2026",
        "y_title": "Средняя цена, млн ₸",
        "y_format": "float2",
    },
    "mean_ppm_k": {
        "key": "mean_ppm_k",
        "label": "Средняя цена за м², тыс ₸/м² — 14 фев–апр 2026",
        "filename": "14feb_to_apr_2026_our_filter_date_mean_ppm_k.csv",
        "title": "Средняя цена за м² — 14 фев–апр 2026",
        "y_title": "Средняя цена за м², тыс ₸/м²",
        "y_format": "float1",
    },
}


def _public_dataset_meta():
    return [
        {k: v[k] for k in ("key", "label", "filename", "title", "y_title", "y_format")}
        for v in DATASETS.values()
    ]


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.get("/api/default-datasets")
def default_datasets():
    return jsonify({"datasets": _public_dataset_meta()})


@app.post("/api/unlock-default-data")
def unlock_default_data():
    if not DEFAULT_DATA_PASSWORD:
        return jsonify({
            "ok": False,
            "error": "DEFAULT_DATA_PASSWORD is not set on the server. Add it in Render Environment Variables."
        }), 500

    payload = request.get_json(silent=True) or {}
    password = str(payload.get("password", ""))

    if password == DEFAULT_DATA_PASSWORD:
        session["default_data_unlocked"] = True
        return jsonify({"ok": True})

    session.pop("default_data_unlocked", None)
    return jsonify({"ok": False, "error": "Неверный пароль"}), 403


@app.get("/api/data/<key>")
def get_data(key: str):
    if not session.get("default_data_unlocked"):
        return jsonify({"error": "Сначала активируйте меню паролем"}), 401

    ds = DATASETS.get(key)
    if not ds:
        return jsonify({"error": "Неизвестный dataset"}), 404

    path = DATA_DIR / ds["filename"]
    if not path.exists():
        return jsonify({"error": f"CSV file not found: {ds['filename']}"}), 404

    return send_file(path, mimetype="text/csv; charset=utf-8", as_attachment=False, download_name=ds["filename"])


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
