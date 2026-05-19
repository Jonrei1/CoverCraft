import os
import argparse
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.environ["GROQ_API_KEY"])


def generate(job_path: str, resume_path: str, output_path: str = None):
    job_desc = open(job_path).read()
    resume = open(resume_path).read()

    prompt = f"""You are a professional career coach. Write a tailored, concise cover letter (max 4 paragraphs) for the job below.
Match the tone of the job description. Highlight the most relevant experience from the resume.
End with a brief skills gap analysis: what the applicant is missing and how to address it.

--- JOB DESCRIPTION ---
{job_desc}

--- RESUME ---
{resume}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
    )

    result = response.choices[0].message.content

    if output_path:
        with open(output_path, "w") as f:
            f.write(result)
        print(f"Saved to {output_path}")
    else:
        print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI cover letter generator via Groq")
    parser.add_argument("--job", default="job_desc.txt", help="Path to job description file")
    parser.add_argument("--resume", default="resume.txt", help="Path to resume file")
    parser.add_argument("--output", default=None, help="Optional: save output to a file")
    args = parser.parse_args()

    generate(args.job, args.resume, args.output)
