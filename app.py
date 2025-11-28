import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from crew_setup import (
    run_astro_reading,
    sun_sign_calculator,
    moon_sign_insight,
    numerology_from_dob,
)

load_dotenv()

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


# Full birth-chart reading
@app.route("/api/reading", methods=["POST"])
def api_reading():
    try:
        data = request.get_json() or {}
        name = data.get("name", "").strip()
        dob = data.get("dob", "").strip()
        tob = data.get("tob", "").strip()
        place = data.get("place", "").strip()

        if not (name and dob and tob and place):
            return jsonify({"error": "Please provide name, date of birth, time of birth and place."}), 400

        report = run_astro_reading(name, dob, tob, place)
        return jsonify({"report": report})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Sun sign
@app.route("/api/sun-sign", methods=["POST"])
def api_sun_sign():
    try:
        data = request.get_json() or {}
        dob = data.get("dob", "").strip()
        if not dob:
            return jsonify({"error": "Date of birth is required."}), 400
        result = sun_sign_calculator(dob)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Moon sign
@app.route("/api/moon-sign", methods=["POST"])
def api_moon_sign():
    try:
        data = request.get_json() or {}
        dob = data.get("dob", "").strip()
        tob = data.get("tob", "").strip()
        place = data.get("place", "").strip()
        if not (dob and tob and place):
            return jsonify({"error": "Date, time and place of birth are required."}), 400
        result = moon_sign_insight(dob, tob, place)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Numerology
@app.route("/api/numerology", methods=["POST"])
def api_numerology():
    try:
        data = request.get_json() or {}
        dob = data.get("dob", "").strip()
        if not dob:
            return jsonify({"error": "Date of birth is required."}), 400
        result = numerology_from_dob(dob)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
