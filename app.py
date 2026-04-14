# 📄 PDF Reader
from flask import Flask, request, render_template
from PyPDF2 import PdfReader
from openai import OpenAI
import os

app = Flask(__name__)

# 🔐 Correct way: read API key from environment variable
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def extract_text(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        content = page.extract_text()
        if content:
            text += content
    return text


def summarize_text(text):
    prompt = f"""
    Do the following:
    1. Give a short summary
    2. Convert into bullet points
    3. Explain like I'm 5
    4. Extract key terms

    Text:
    {text[:5000]}
    """

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=prompt
        )
        return response.output[0].content[0].text

    except Exception as e:
        return f"Error: {str(e)}"


@app.route("/", methods=["GET", "POST"])
def index():
    result = ""

    if request.method == "POST":
        text = ""

        # 📄 If PDF uploaded
        if "pdf" in request.files and request.files["pdf"].filename != "":
            file = request.files["pdf"]
            text = extract_text(file)

        # ✍️ If text entered
        elif request.form.get("text"):
            text = request.form.get("text")

        if text.strip():
            result = summarize_text(text)
        else:
            result = "Please upload a PDF or enter text."

    return render_template("index.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)