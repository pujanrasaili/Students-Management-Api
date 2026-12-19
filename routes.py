from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import IntegrityError

from models import db, Student
from student_validation import validate_student_data


students_bp = Blueprint("students", __name__)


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
@jwt_required()
def get_students():
    search = request.args.get("search", "")
    course = request.args.get("course", "")
    query = Student.query

    if search:
        query = query.filter(
            (Student.first_name.ilike(f"%{search}%")) |
            (Student.last_name.ilike(f"%{search}%")) |
            (Student.student_id.ilike(f"%{search}%"))
        )

    if course:
        query = query.filter(Student.course.ilike(f"%{course}%"))

    students = query.all()

    return jsonify({
        "students": [s.to_dict() for s in students],
        "total": len(students)
    }), 200


@students_bp.route("/api/students/<int:id>", methods=["GET"])
@jwt_required()
def get_student(id):
    student = db.get_or_404(Student, id)
    return jsonify(student.to_dict()), 200


@students_bp.route("/api/students", methods=["POST"])
@jwt_required()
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
@jwt_required()
def update_student(id):
    student = db.get_or_404(Student, id)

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
@jwt_required()
def delete_student(id):
    student = db.get_or_404(Student, id)
    db.session.delete(student)

    failure = commit_student_changes()

    if failure:
        return failure

    return jsonify({"message": "Student deleted"}), 200


@students_bp.route("/api/students/stats", methods=["GET"])
@jwt_required()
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
