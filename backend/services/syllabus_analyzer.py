
import os
import json
import re

from dotenv import load_dotenv
from groq import Groq

from backend.models.syllabus_schema import Syllabus


load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


# --------------------------------------------------
# 1. REGEX EXTRACTION
# --------------------------------------------------

def extract_course_name(text):

    match = re.search(
        r"(?im)^\s*(.+?)\s+Syllabus\s*$",
        text
    )

    return match.group(1).strip() if match else None

def extract_institution(text):

    match = re.search(
        r"(?im)^\s*(Deccansoft Software Services)\s*$",
        text
    )

    if match:
        return match.group(1).strip()

    return None


def extract_overview(text):

    match = re.search(
        r"(?is)Overview:\s*(.*?)(?=Course Objectives:)",
        text
    )

    return " ".join(match.group(1).split()) if match else None


def extract_objectives(text):

    match = re.search(
        r"(?is)Course Objectives:\s*(.*?)(?=Pre-requisite)",
        text
    )

    if not match:
        return []

    objectives = re.findall(
        r"\s*(.*?)(?=\n\s*|\Z)",
        match.group(1),
        re.DOTALL
    )

    return [" ".join(obj.split()) for obj in objectives]


def extract_prerequisites(text):

    match = re.search(
        r"(?is)Pre-requisite\s*/\s*Target Audience:\s*(.*?)(?=Module\s+1)",
        text
    )

    return " ".join(match.group(1).split()) if match else None


def extract_modules(text):

    # Recognize Module, Unit, Chapter and Part headings
    pattern = (
        r"(?im)^\s*"
        r"(?:Module|Unit|Chapter|Part)"
        r"\s*[-:]?\s*"
        r"(\d+|[IVXLCDM]+|[A-Z])"
        r"\s*(?:[:.)\-–—]+\s*|\s+)"
        r"(.+?)\s*$"
    )

    matches = list(re.finditer(pattern, text))

    modules = []

    # Convert Arabic, Roman and alphabetical numbering
    def convert_number(value):

        value = value.upper()

        # Arabic numbers: 1, 2, 3...
        if value.isdigit():
            return int(value)

        roman_values = {
            'I': 1,
            'V': 5,
            'X': 10,
            'L': 50,
            'C': 100,
            'D': 500,
            'M': 1000
        }

        # Roman numerals: I, II, IV, V, X...
        if all(char in roman_values for char in value):

            result = 0

            for i in range(len(value)):

                current = roman_values[value[i]]

                if (
                    i + 1 < len(value)
                    and current < roman_values[value[i + 1]]
                ):
                    result -= current

                else:
                    result += current

            return result

        # Alphabetical numbering: A = 1, B = 2...
        if len(value) == 1 and value.isalpha():
            return ord(value) - ord('A') + 1

        return None

    # Extract each module's content
    for i, match in enumerate(matches):

        start = match.end()

        end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        module_content = text[start:end]

        # Remove concluding sections
        module_content = re.split(
            r"(?i)Real-time Project|At the end of the course",
            module_content
        )[0]

        # Extract topics
        topics = re.findall(
            r"(?m)^\s*(?:|[•●▪◦])\s*(.+)$",
            module_content
        )

        modules.append({

            "unit_number": convert_number(match.group(1)),

            "unit_title": match.group(2).strip(),

            "topics": [
                topic.strip() for topic in topics
            ]

        })

    return modules


# --------------------------------------------------
# 2. RULE-BASED SYLLABUS EXTRACTION
# --------------------------------------------------

def extract_syllabus_structure(text):

    return {

        "university": None,

        "institution": extract_institution(text),

        "subject": extract_course_name(text),

        "course_code": None,

        "overview": extract_overview(text),

        "prerequisites": extract_prerequisites(text),

        "course_objectives": extract_objectives(text),

        "course_outcomes": [],

        "units": extract_modules(text)

    }


# --------------------------------------------------
# 3. LLM-BASED EXTRACTION
# --------------------------------------------------

def extract_using_llm(text):

    prompt = f"""
    You are an expert academic syllabus analyzer.

    Extract the syllabus structure from the following document.

    Return ONLY valid JSON.

    Required structure:

    {{
        "university": null,
        "subject": null,
        "course_code": null,
        "overview": null,
        "prerequisites": null,
        "course_objectives": [],
        "course_outcomes": [],
        "units": [
            {{
                "unit_number": 1,
                "unit_title": null,
                "topics": []
            }}
        ]
    }}

    RULES:

    1. Extract all available information.
    2. Do not invent missing information.
    3. Preserve the original meaning.
    4. Identify units, modules, chapters or equivalent sections.
    5. Map those sections into the units field.
    6. Return empty lists for unavailable list fields.
    7. Return null for unavailable optional string fields.

    DOCUMENT:

    {text}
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

    # Handle accidental Markdown code fences
    result = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        result,
        flags=re.IGNORECASE
    )

    return json.loads(result)


# --------------------------------------------------
# 4. MAIN SYLLABUS ANALYZER
# --------------------------------------------------

def analyze_syllabus(text):

    # Step 1: Rule-based extraction
    syllabus_data = extract_syllabus_structure(text)

    # Step 2: Check whether core structural extraction succeeded
    has_subject = bool(syllabus_data["subject"])

    has_units = bool(syllabus_data["units"])

    has_topics = any(
        unit["topics"]
        for unit in syllabus_data["units"]
    )

    # Step 3: Use LLM only if structural extraction fails
    if not (has_subject and has_units and has_topics):

        llm_data = extract_using_llm(text)

        # Step 4: Fill missing information
        for field, value in llm_data.items():

            if not syllabus_data.get(field) and value:
                syllabus_data[field] = value

    # Step 5: Validate using Pydantic
    validated_syllabus = Syllabus.model_validate(
        syllabus_data
    )

    return validated_syllabus.model_dump()