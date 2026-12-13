import re

from backend.services.pdf_processor import extract_text_from_pdf


file_path = "data/uploads/syllabus.pdf"

pages = extract_text_from_pdf(file_path)

full_text = "\n".join(
    page["text"] for page in pages
)


# 1. Extract course name

def extract_course_name(text):

    match = re.search(
        r"(?im)^\s*(.+?)\s+Syllabus\s*$",
        text
    )

    if match:
        return match.group(1).strip()

    return None


# 2. Extract course overview

def extract_overview(text):

    match = re.search(
        r"(?is)Overview:\s*(.*?)(?=Course Objectives:)",
        text
    )

    if match:
        return " ".join(match.group(1).split())

    return None


# 3. Extract course objectives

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

    return [
        " ".join(obj.split())
        for obj in objectives
    ]


# 4. Extract prerequisites

def extract_prerequisites(text):

    match = re.search(
        r"(?is)Pre-requisite\s*/\s*Target Audience:\s*(.*?)(?=Module\s+1)",
        text
    )

    if match:
        return " ".join(match.group(1).split())

    return None


# 5. Extract modules

def extract_modules(text):

    pattern = (
        r"(?im)^\s*Module\s+(\d+)\s*[:-]+\s*(.+?)\s*$"
    )

    matches = list(re.finditer(pattern, text))

    modules = []

    for i, match in enumerate(matches):

        start = match.end()

        end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        module_content = text[start:end]

        # Stop before the concluding section
        module_content = re.split(
            r"(?i)Real-time Project|At the end of the course",
            module_content
        )[0]

        topics = re.findall(
            r"(?m)^\s*\s*(.+)$",
            module_content
        )

        modules.append({
            "module_number": int(match.group(1)),
            "module_name": match.group(2).strip(),
            "topics": [
                topic.strip() for topic in topics
            ]
        })

    return modules


# Run extraction

course_name = extract_course_name(full_text)
overview = extract_overview(full_text)
objectives = extract_objectives(full_text)
prerequisites = extract_prerequisites(full_text)
modules = extract_modules(full_text)


# Display results

print("=" * 60)
print("SYLLABUS EXTRACTION RESULT")
print("=" * 60)

print("\nCourse Name:", course_name)

print("\nOverview:")
print(overview)

print("\nCourse Objectives:")

for objective in objectives:
    print("-", objective)

print("\nPrerequisites:")
print(prerequisites)

print("\nModules:")

for module in modules:

    print(
        f"\nModule {module['module_number']}: "
        f"{module['module_name']}"
    )

    for topic in module["topics"]:
        print("  -", topic)


print("\n" + "=" * 60)
print("EXTRACTION SUMMARY")
print("=" * 60)

print("Total Pages:", len(pages))
print("Total Objectives:", len(objectives))
print("Total Modules:", len(modules))
print(
    "Total Topics:",
    sum(len(module["topics"]) for module in modules)
)