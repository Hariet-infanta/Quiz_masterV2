from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Quiz, Question, Score,QuizAttempt
from datetime import datetime

quiz_bp = Blueprint('quiz', __name__)
# ------------------- Get Questions for a Quiz -------------------
@quiz_bp.route('/<int:quiz_id>/questions', methods=['GET'])
@jwt_required()
def get_quiz_questions(quiz_id):
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    return jsonify([
        {
            'id': q.id,
            'question_statement': q.question_statement,
            'options': [q.option1, q.option2, q.option3, q.option4]
        } for q in questions
    ])

# ------------------- Submit a Quiz Attempt (user side) -------------------
@quiz_bp.route('/<int:quiz_id>/submit', methods=['POST'])
@jwt_required()
def submit_quiz(quiz_id):
    data = request.get_json()
    user_id = get_jwt_identity()

    answers = data.get('answers', {})
    time_taken = data.get('time_taken', 0)

    questions = Question.query.filter_by(quiz_id=quiz_id).all()

    correct = 0
    wrong = 0

    for q in questions:
        selected_option_id = answers.get(str(q.id))
        if selected_option_id:
            
            correct_option = next((opt for opt in q.options if opt.is_correct), None)
            if correct_option and selected_option_id == correct_option.id:
                correct += 1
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

    return jsonify({'message': 'Quiz submitted', 'score': correct}), 200
