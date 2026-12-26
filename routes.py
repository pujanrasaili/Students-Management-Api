from flask import Blueprint, request, jsonify, abort
from access_control import student_access_required
from rate_limiter import limiter
from sqlalchemy.exc import IntegrityError

from models import db, Student
from student_validation import validate_student_data


students_bp = Blueprint("students", __name__)


def get_student_or_404(student_id):
    # SQLite INTEGER values use signed 64-bit storage.
    if not 1 <= student_id <= 2**63 - 1:
        abort(404)

    return db.get_or_404(Student, student_id)


def find_student_conflict(data, exclude_id=None):
    fields = {
        "student_id": "Student ID",
        "email": "Email address"
    }

    for field, label in fields.items():
        if field not in data:
            continue

        query = Student.query.filter_by(**{field: data[field]})

        if exclude_id is not None:
            query = query.filter(Student.id != exclude_id)

        if query.first() is not None:
            return f"{label} already exists"

    return None


def commit_student_changes():
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "message": "Student record conflicts with existing data"
        }), 400

    return None


@students_bp.route("/api/students", methods=["GET"])
@student_access_required("admin", "reader")
@limiter.limit("120 per minute")
def get_students():
    search = request.args.get("search", "")
    course = request.args.get("course", "")
    query = Student.query

    if search:
        query = query.filter(
            (Student.first_name.icontains(search, autoescape=True)) |
            (Student.last_name.icontains(search, autoescape=True)) |
            (Student.student_id.icontains(search, autoescape=True))
        )

    if course:
        query = query.filter(Student.course.icontains(course, autoescape=True))

    try:
        page = int(request.args.get("page", "1"))
        per_page = int(request.args.get("per_page", "20"))
    except ValueError:
        return jsonify({
            "message": "Page and per_page must be integers"
        }), 400

    if not 1 <= page <= 1000000:
        return jsonify({"message": "Invalid page number"}), 400

    if not 1 <= per_page <= 100:
        return jsonify({"message": "Invalid page size"}), 400

    pagination = query.order_by(Student.id.asc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return jsonify({
        "students": [student.to_dict() for student in pagination.items],
        "total": pagination.total,
        "page": pagination.page,
        "per_page": pagination.per_page,
        "pages": pagination.pages,
        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev
    }), 200


@students_bp.route("/api/students/<int:id>", methods=["GET"])
@student_access_required("admin", "reader")
@limiter.limit("120 per minute")
def get_student(id):
    student = get_student_or_404(id)
    return jsonify(student.to_dict()), 200


@students_bp.route("/api/students", methods=["POST"])
@student_access_required("admin")
@limiter.limit("30 per minute")
def add_student():
    data, error = validate_student_data(request.get_json(silent=True))

    if error:
        return jsonify({"message": error}), 400

    conflict = find_student_conflict(data)

    if conflict:
        return jsonify({"message": conflict}), 400

    student = Student(**data)
    db.session.add(student)

    failure = commit_student_changes()

    if failure:
        return failure

    return jsonify({
        "message": "Student added",
        "student": student.to_dict()
    }), 201


@students_bp.route("/api/students/<int:id>", methods=["PUT"])
@student_access_required("admin")
@limiter.limit("30 per minute")
def update_student(id):
    student = get_student_or_404(id)

    data, error = validate_student_data(
        request.get_json(silent=True), partial=True
    )

    if error:
        return jsonify({"message": error}), 400

    conflict = find_student_conflict(data, exclude_id=id)

    if conflict:
        return jsonify({"message": conflict}), 400

    for key, value in data.items():
        setattr(student, key, value)

    failure = commit_student_changes()

    if failure:
        return failure

    return jsonify({
        "message": "Student updated",
        "student": student.to_dict()
    }), 200


@students_bp.route("/api/students/<int:id>", methods=["DELETE"])
@student_access_required("admin")
@limiter.limit("30 per minute")
def delete_student(id):
    student = get_student_or_404(id)
    db.session.delete(student)

    failure = commit_student_changes()

    if failure:
        return failure

    return jsonify({"message": "Student deleted"}), 200


@students_bp.route("/api/students/stats", methods=["GET"])
@student_access_required("admin", "reader")
@limiter.limit("60 per minute")
def get_stats():
    total = Student.query.count()
    avg_gpa = db.session.query(db.func.avg(Student.gpa)).scalar() or 0

    courses = db.session.query(
        Student.course, db.func.count(Student.id)
    ).group_by(Student.course).all()

    return jsonify({
        "total_students": total,
        "average_gpa": round(avg_gpa, 2),
        "students_per_course": {c: n for c, n in courses}
    }), 200
