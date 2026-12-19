import os
import gradio as gr
from google import genai
from pypdf import PdfReader

# API key will be added securely in deployment settings
api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Please add GEMINI_API_KEY in the app's Secrets settings.")

client = genai.Client(api_key=api_key)
MODEL = "gemini-3.5-flash-lite"

def ask_ai(prompt):
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        return response.text or "No answer received."
    except Exception as e:
        return f"Something went wrong: {str(e)}"

def personal_assistant(message, history):
    return ask_ai(
        "You are Gracy AI, a helpful personal assistant. "
        "Answer clearly, politely and honestly.\n\n"
        f"Question: {message}"
    )

def career_guidance(message, history):
    return ask_ai(
        "Act as a friendly career guide for fresh graduates. "
        "Give practical advice for Business Analyst and entry-level jobs.\n\n"
        f"Question: {message}"
    )

def english_practice(message, history):
    return ask_ai(
        "Act as a supportive English teacher. Correct grammar, "
        "explain mistakes simply and provide a better sentence.\n\n"
        f"Student message: {message}"
    )

def interview_practice(message, history):
    return ask_ai(
        "Act as a Business Analyst interviewer. Ask one question at a time. "
        "Evaluate the candidate's answer, give a score out of 10, "
        "explain improvements and then ask the next question.\n\n"
        f"Candidate's answer: {message}"
    )

def general_chat(message, history):
    return ask_ai(message)

def resume_analyzer(file, job_description):
    if file is None:
        return "Please upload a resume PDF."

    try:
        reader = PdfReader(file)
        resume_text = ""

        for page in reader.pages:
            resume_text += page.extract_text() or ""

        if not resume_text.strip():
            return "No readable text found in this PDF."

        prompt = f"""
        Analyse this resume for the target job.

        RESUME:
        {resume_text}

        JOB DESCRIPTION:
        {job_description or "Business Analyst Fresher"}

        Give:
        1. Resume strengths
        2. Matching skills
        3. Missing skills
        4. Improvement suggestions
        5. Interview questions

        Do not invent qualifications or experience.
        Do not guarantee a job match percentage.
        """

        return ask_ai(prompt)

    except Exception as e:
        return f"Error: {str(e)}"


with gr.Blocks(title="Gracy AI - Smart Personal Assistant") as app:

    gr.Markdown("# Gracy AI – Smart Personal Assistant")
    gr.Markdown(
        "**Created by Gracy Pal** | Python • Gemini AI • Gradio"
    )

    with gr.Tab("Personal Assistant"):
        gr.ChatInterface(
            fn=personal_assistant,
            title="Personal AI Assistant"
        )

    with gr.Tab("Resume Analyzer"):
        resume_file = gr.File(
            label="Upload Resume PDF",
            file_types=[".pdf"],
            type="filepath"
        )
        job_description = gr.Textbox(
            label="Job Description",
            placeholder="Paste the job description here..."
        )
        analyze_button = gr.Button("Analyze Resume")
        resume_output = gr.Textbox(
            label="Resume Analysis",
            lines=15
        )
        analyze_button.click(
            fn=resume_analyzer,
            inputs=[resume_file, job_description],
            outputs=resume_output
        )

    with gr.Tab("Career Guidance"):
        gr.ChatInterface(
            fn=career_guidance,
            title="Career Advisor"
        )

    with gr.Tab("English Practice"):
        gr.ChatInterface(
            fn=english_practice,
            title="Practice English"
        )

    with gr.Tab("Interview Preparation"):
        gr.ChatInterface(
            fn=interview_practice,
            title="Business Analyst Mock Interview"
        )

    with gr.Tab("General AI Chat"):
        gr.ChatInterface(
            fn=general_chat,
            title="Ask Anything"
        )

if __name__ == "__main__":
    app.launch()
