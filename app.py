import os
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from resume_parser import extract_text
from matcher import analyze_resume_match

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return response


@app.route("/", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "service": "Resume Screening Service", "port": 8000})


@app.route("/match", methods=["POST", "OPTIONS"])
def match():
    if request.method == "OPTIONS":
        return jsonify({"status": "ok"}), 200

    try:
        resume_text = ""
        job_desc = ""

        # Check JSON payload
        if request.is_json:
            data = request.get_json() or {}
            resume_text = data.get("resume", "") or data.get("resume_text", "")
            job_desc = data.get("job", "") or data.get("job_desc", "")

        # Check form-data / multipart
        if not resume_text:
            if "resume" in request.files:
                resume_file = request.files["resume"]
                if resume_file and resume_file.filename:
                    filename = secure_filename(resume_file.filename)
                    file_path = os.path.join(UPLOAD_FOLDER, filename)
                    resume_file.save(file_path)
                    try:
                        resume_text = extract_text(file_path)
                    finally:
                        # Clean up temp upload if desired, or keep
                        pass
            elif "resume_text" in request.form:
                resume_text = request.form.get("resume_text", "")
            elif "resume" in request.form:
                resume_text = request.form.get("resume", "")

        if not job_desc:
            job_desc = request.form.get("job", "") or request.form.get("job_desc", "")

        if not resume_text or not resume_text.strip():
            return jsonify({"error": "Resume file or resume text is required"}), 400

        if not job_desc or not job_desc.strip():
            return jsonify({"error": "Job description is required"}), 400

        result_data = analyze_resume_match(resume_text, job_desc)
        score = result_data.get("match_score", 0.0)

        if score >= 80:
            result = "Selected"
        elif score >= 45:
            result = "Processing"
        else:
            result = "Rejected"

        return jsonify({
            "match_score": score,
            "result": result,
            "matched_skills": result_data.get("matched_skills", []),
            "missing_skills": result_data.get("missing_skills", []),
            "skills_score": result_data.get("skill_score", 0.0),
            "skill_score": result_data.get("skill_score", 0.0),
            "similarity_score": result_data.get("similarity_score", 0.0)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=False)
