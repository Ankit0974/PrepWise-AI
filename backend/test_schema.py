from backend.models.syllabus_schema import Syllabus

data = {
    "subject": "Advanced Java",
    "course_code": "BTXCSA1101",
    "units": [
        {
            "unit_number": 1,
            "unit_title": "Introduction to Java",
            "topics": [
                "OOP Concepts",
                "Inheritance",
                "Polymorphism"
            ]
        }
    ]
}

syllabus = Syllabus(**data)

print(syllabus.model_dump_json(indent=4))

