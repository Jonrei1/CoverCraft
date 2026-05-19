import os
import io

from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq
from dotenv import load_dotenv
import pypdf

load_dotenv()

app = Flask(__name__)
CORS(app)

client = Groq(api_key=os.environ["GROQ_API_KEY"])


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = pypdf.PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text.strip()


@app.route("/generate", methods=["POST"])
def generate():
    resume_text = ""

    # Handle PDF upload
    if "resume_pdf" in request.files:
        pdf_file = request.files["resume_pdf"]
        resume_text = extract_text_from_pdf(pdf_file.read())
    elif "resume_text" in request.form:
        resume_text = request.form["resume_text"].strip()

    job_desc = request.form.get("job_desc", "").strip()

    if not resume_text:
        return jsonify({"error": "No resume provided."}), 400
    if not job_desc:
        return jsonify({"error": "No job description provided."}), 400

    # Single fixed model (no chooser needed)
    model = "llama-3.1-8b-instant"

    prompt = f"""You are a professional career coach. Write a tailored, concise cover letter (max 4 paragraphs) for the job below.
Match the tone of the job description. Highlight the most relevant experience from the resume.
After the cover letter, add a section called "Skills Gap Analysis" listing what the applicant may be missing and how to address it.

--- JOB DESCRIPTION ---
{job_desc}

--- RESUME ---
{resume_text}
"""

    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )

    result = response.choices[0].message.content
    return jsonify({"result": result})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
