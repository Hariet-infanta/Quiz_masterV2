from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_cors import cross_origin
from models import db, Subject, Chapter, Quiz, Score, QuizAttempt,Question,Option
from datetime import datetime
from pytz import timezone, utc


user_bp = Blueprint('user', __name__, url_prefix='/user')



def format_date_safe(value):
    if not value:
        return ""
    try:
        return value.strftime('%Y-%m-%d')
    except Exception:
        return str(value)[:10]

# ======================== USER ======================= 
@user_bp.route('/subjects', methods=['GET'])
@jwt_required(optional=True)
def get_subjects_for_users():
    subjects = Subject.query.all()
    return jsonify([
        {
            "id": s.id,
            "name": s.name
        } for s in subjects
    ]), 200


@user_bp.route('/chapters/subject/<int:subject_id>', methods=['GET'])
@jwt_required(optional=True)
def get_chapters_for_subject(subject_id):
    chapters = Chapter.query.filter_by(subject_id=subject_id).all()
    return jsonify([
        {
            "id": c.id,
            "name": c.name,
            "subject_id": c.subject_id
        } for c in chapters
    ]), 200


@user_bp.route('/quizzes/chapter/<int:chapter_id>', methods=['GET'])
@jwt_required()
def get_quizzes_for_chapter(chapter_id):
    quizzes = Quiz.query.filter_by(chapter_id=chapter_id).all()
    quiz_list = []

    for q in quizzes:
        quiz_list.append({
            "quiz_id": q.id,
            "title": q.name,
            "remarks": q.remarks or "",
            "date": format_date_safe(q.date_of_quiz),
            "duration": f"{q.time_duration} minutes" if q.time_duration else "0 minutes"
        })

    return jsonify(quiz_list), 200


# ================== Attempting Quiz ========================
@user_bp.route('/quiz/<int:quiz_id>', methods=['GET', 'OPTIONS'])
@cross_origin(origins="http://localhost:5173", supports_credentials=True)
@jwt_required()
def get_quiz_questions(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = [
        {
            'id': q.id,
            'text': q.question_text,
            'options': [opt.option_text for opt in q.options]
        }
        for q in quiz.questions
    ]
    return jsonify({
        'quiz_id': quiz.id,
        'title': quiz.name,
        'duration': f"{quiz.time_duration} minutes" if quiz.time_duration else "0 minutes",
        'questions': questions
    })

@user_bp.route('/quiz/<int:quiz_id>/submit', methods=['POST'])
@jwt_required()
def submit_quiz(quiz_id):
    user_id = get_jwt_identity()
    data = request.get_json()

    answers = data.get('answers')  
    time_taken = data.get('time_taken', 0)

    if not answers:
        return jsonify({"msg": "No answers provided"}), 400

    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    if not questions:
        return jsonify({"msg": "Quiz not found"}), 404

    correct = 0
    wrong = 0

    for q in questions:
        selected = answers.get(str(q.id))
        correct_option = next((opt.option_text for opt in q.options if opt.is_correct), None)

        if selected:
            if selected == correct_option:
                correct += 1
            else:
                wrong += 1
        else:
            wrong += 1  

    
    attempt = QuizAttempt(
        user_id=user_id,
        quiz_id=quiz_id,
        total_scored=correct,
        correct_answers=correct,
        wrong_answers=wrong,
        time_taken=time_taken,
        time_stamp_of_attempt=datetime.utcnow()
    )

    db.session.add(attempt)
    db.session.commit()

    return jsonify({
        "msg": "Quiz submitted successfully",
        "score": correct,
        "total": len(questions)
    }), 200

@user_bp.route('/attempts', methods=['GET'])
@jwt_required()
def get_attempts():
    user_id = get_jwt_identity()
    attempts = Score.query.filter_by(user_id=user_id).all()

    result = []
    for a in attempts:
        result.append({
            'quiz_id': a.quiz_id,
            'quiz_title': a.quiz.name if a.quiz else "",
            'score': a.score,
            'date': format_date_safe(a.quiz.date_of_quiz) if a.quiz else ""
        })

    return jsonify(result), 200


@user_bp.route('/summary-scores', methods=['GET'])
@jwt_required()
def get_summary_scores():
    user_id = get_jwt_identity()

    from sqlalchemy import func

    results = (
        db.session.query(
            Subject.name.label('subject'),
            func.avg(Score.score).label('average_score')
        )
        .join(Quiz, Score.quiz_id == Quiz.id)
        .join(Subject, Quiz.subject_id == Subject.id)
        .filter(Score.user_id == user_id)
        .group_by(Subject.id)
        .all()
    )

    summary = [{'subject': r.subject, 'average_score': round(r.average_score, 2)} for r in results]
    return jsonify(summary), 200


@user_bp.route('/quiz_attempts', methods=['GET'])
@jwt_required()
def user_quiz_attempts():
    user_id = get_jwt_identity()
    attempts = QuizAttempt.query.filter_by(user_id=user_id).order_by(QuizAttempt.time_stamp_of_attempt.desc()).all()

    result = []
    for a in attempts:
        result.append({
            'quiz_name': a.quiz.name if a.quiz else "Unknown Quiz",
            'submitted_at': a.time_stamp_of_attempt.strftime('%Y-%m-%d %H:%M') if a.time_stamp_of_attempt else "",
            'time_taken': a.time_taken or 0,
            'total_score': a.total_scored,
            'correct': a.correct_answers,
            'wrong': a.wrong_answers
        })
    return jsonify(result), 200

@user_bp.route('/average-scores-per-quiz', methods=['GET'])
@jwt_required()
def average_scores_per_quiz():
    user_id = get_jwt_identity()

    from sqlalchemy import func

    results = (
        db.session.query(
            Quiz.name.label('quiz_name'),
            func.avg(QuizAttempt.total_scored).label('avg_score')
        )
        .join(Quiz, QuizAttempt.quiz_id == Quiz.id)
        .filter(QuizAttempt.user_id == user_id)
        .group_by(Quiz.id)
        .order_by(Quiz.name)
        .all()
    )

    summary = [{'quiz_name': r.quiz_name, 'avg_score': round(r.avg_score, 2)} for r in results]
    return jsonify(summary), 200



@user_bp.route("/export-quiz-csv", methods=["POST", "OPTIONS"])
@jwt_required()
def export_csv():   
    if request.method == 'OPTIONS':
        return jsonify({"ok": True}), 200

    from task import export_user_quiz_report
    user_id = get_jwt_identity()
    export_user_quiz_report.delay(user_id)
    return jsonify({"message": "Export started! You'll get an email soon."}), 202
