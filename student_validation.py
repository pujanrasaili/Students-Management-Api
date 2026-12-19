import re


TEXT_FIELDS = {
    "student_id": 20,
    "first_name": 50,
    "last_name": 50,
    "email": 100,
    "course": 100
}

REQUIRED_FIELDS = set(TEXT_FIELDS) | {"year"}
ALLOWED_FIELDS = REQUIRED_FIELDS | {"gpa"}


def validate_student_data(data, partial=False):
    if not isinstance(data, dict):
        return None, "A JSON object is required"

    if not data:
        return None, "Student data is required"

    unknown = set(data) - ALLOWED_FIELDS

    if unknown:
        return None, "Unknown fields: " + ", ".join(sorted(unknown))

    if not partial:
        missing = REQUIRED_FIELDS - set(data)

        if missing:
            return None, "Missing fields: " + ", ".join(sorted(missing))

    validated = {}

    for field, value in data.items():
        if field in TEXT_FIELDS:
            if not isinstance(value, str) or not value.strip():
                return None, f"{field} must be a non-empty string"

            value = value.strip()

            if len(value) > TEXT_FIELDS[field]:
                return None, f"{field} exceeds the maximum length"

            if field == "email":
                if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
                    return None, "Invalid email address"

        elif field == "year":
            if type(value) is not int or not 1 <= value <= 10:
                return None, "Year must be an integer from 1 to 10"

        elif field == "gpa":
            if type(value) not in (int, float) or not 0 <= value <= 4:
                return None, "GPA must be a number from 0 to 4"

            value = float(value)

        validated[field] = value

    return validated, None
