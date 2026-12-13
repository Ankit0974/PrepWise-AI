import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def classify_document(text):

    sample_text = text[:8000]

    prompt = f"""
    You are an expert academic document classification system.

    Your task is to classify the given document into EXACTLY
    ONE of these categories:

    SYLLABUS
    PYQ
    STUDY_NOTES

    Follow these classification rules carefully.

    1. SYLLABUS:
       - Contains unit-wise curriculum.
       - Contains course objectives and learning outcomes.
       - Lists topics and subtopics to be studied.
       - Describes the academic course structure.

    2. PYQ:
       - Contains questions from an examination.
       - Contains question numbers such as Q1, Q2, etc.
       - May contain marks such as 2, 5, 10 or 15 marks.
       - May contain sections such as Section A, Section B.
       - May contain instructions like Attempt any five.
       - Questions are presented for students to answer.

       IMPORTANT:
       If the document primarily contains examination
       questions, classify it as PYQ even if those questions
       discuss academic concepts.

    3. STUDY_NOTES:
       - Contains explanations of concepts.
       - Contains definitions and descriptions.
       - Contains detailed educational content.
       - Primarily teaches rather than tests knowledge.

    DECISION RULE:

    Classify based on the PRIMARY PURPOSE of the document,
    not merely the presence of technical terminology.

    A question paper containing academic questions is PYQ,
    NOT STUDY_NOTES.

    Return ONLY one category:
    SYLLABUS, PYQ, or STUDY_NOTES.

    DOCUMENT CONTENT:

    {sample_text}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    result = response.choices[0].message.content.strip()

    return result