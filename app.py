from flask import Flask, request, jsonify
from resume_parser import extract_text
from matcher import analyze_resume_match
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/match", methods=["POST"])
def match():
    try:
        if "resume" not in request.files:
            return jsonify({"error": "Resume file is required"}), 400

        resume = request.files["resume"]
        job_desc = request.form.get("job", "")

        if not resume.filename:
            return jsonify({"error": "Invalid resume file"}), 400

        if not job_desc.strip():
            return jsonify({"error": "Job description is required"}), 400

        filename = secure_filename(resume.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        resume.save(file_path)

        resume_text = extract_text(file_path)

        result_data = analyze_resume_match(resume_text, job_desc)
        score = result_data["match_score"]

        if score >= 80:
            result = "Selected"
        elif score >= 45:
            result = "Processing"
        else:
            result = "Rejected"

        return jsonify({
            "match_score": score,
            "result": result,
            "matched_skills": result_data["matched_skills"],
            "missing_skills": result_data["missing_skills"],
            "skills_score": result_data["skills_score"],
            "projects_score": result_data["projects_score"],
            "similarity_score": result_data["similarity_score"]
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(port=8000, debug=True)