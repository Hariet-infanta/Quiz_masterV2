from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Subject, Chapter, Quiz,Question, Option
from datetime import datetime
from extensions import bcrypt
from flask_cors import cross_origin,CORS



admin_bp = Blueprint('admin_bp', __name__, url_prefix='/admin')
CORS(admin_bp,
     supports_credentials=True,
     origins=["http://localhost:5173"],
     allow_headers=["Content-Type", "Authorization"],
     expose_headers=["Content-Type", "Authorization"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]) 

def is_admin():
    identity = get_jwt_identity()  
    user = User.query.get(identity)
    return user is not None and user.is_admin


#--------------------USERS------------------------
@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_all_users():
    identity = get_jwt_identity()
    print("✅ JWT identity:", identity) 

    current_user = User.query.get(identity)
    if not current_user or not current_user.is_admin:
        return jsonify({"message": "Access forbidden"}), 403

    users = User.query.filter_by(is_admin=False).all()
    return jsonify([
        {
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "qualification": u.qualification,
            "dob": str(u.dob) if u.dob else None,
        } for u in users
    ]), 200




@admin_bp.route("/users/<int:user_id>", methods=["DELETE"])
@jwt_required()
def delete_user(user_id):
    identity = get_jwt_identity()
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    if not current_user or not current_user.is_admin:
        return jsonify({"message": "Unauthorized"}), 403

    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted successfully"}), 200


# ------------------- SUBJECTS -------------------


@admin_bp.route('/subjects', methods=['GET'])
@jwt_required()
def get_subjects():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    subjects = Subject.query.all()
    return jsonify({'subjects': [{'id': s.id, 'name': s.name} for s in subjects]})


@admin_bp.route("/subjects", methods=["POST"])
@jwt_required()
def create_subject():
    data = request.get_json()
    name = data.get("name")
    if not name:
        return jsonify({"error": "Name is required"}), 400

    # Check for duplicates
    existing = Subject.query.filter_by(name=name).first()
    if existing:
        return jsonify({"error": "Subject already exists"}), 409

    subject = Subject(name=name)
    db.session.add(subject)
    db.session.commit()

    return jsonify({
        "subject": {
            "id": subject.id,
            "name": subject.name
        }
    }), 201



@admin_bp.route('/subjects/<int:subject_id>', methods=['PUT'])
@cross_origin(origins="http://localhost:5173", supports_credentials=True)
@jwt_required()
def update_subject(subject_id):
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Subject name is required'}), 400

    subject = Subject.query.get_or_404(subject_id)
    subject.name = name
    db.session.commit()
    return jsonify({'message': 'Subject updated'})

@admin_bp.route('/subjects/<int:subject_id>', methods=['DELETE'])
@jwt_required()
def delete_subject(subject_id):
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    subject = Subject.query.get_or_404(subject_id)
    db.session.delete(subject)
    db.session.commit()
    return jsonify({'message': 'Subject deleted'})

@admin_bp.route('/subjects/<int:subject_id>/chapters', methods=['GET'])
@jwt_required()
def fetch_chapters_by_subject(subject_id):
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    chapters = Chapter.query.filter_by(subject_id=subject_id).all()
    return jsonify([{'id': c.id, 'name': c.name} for c in chapters])

# ------------------- CHAPTERS -------------------
@admin_bp.route('/chapters', methods=['GET'])
@jwt_required()
def get_chapters_by_subject():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    subject_id = request.args.get('subject_id')
    if not subject_id:
        return jsonify({'error': 'subject_id is required'}), 400
    
    chapters = Chapter.query.filter_by(subject_id=subject_id).all()
    
    return jsonify({
        'chapters': [
            {'id': c.id, 'name': c.name, 'subject_id': c.subject_id} for c in chapters
        ]
    })

@admin_bp.route('/chapters', methods=['POST'])
@jwt_required()
def create_chapter():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    name = data.get('name')
    subject_id = data.get('subject_id')

    if not name or not subject_id:
        return jsonify({'error': 'Chapter name and subject_id are required'}), 400

    chapter = Chapter(name=name, subject_id=subject_id)
    db.session.add(chapter)
    db.session.commit()
    return jsonify({
        'chapter': {
            'id': chapter.id,
            'name': chapter.name,
            'subject_id': chapter.subject_id
        }
    }), 201
@admin_bp.route('/chapters/<int:chapter_id>', methods=['PUT'])
@jwt_required()
def update_chapter(chapter_id):
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    name = data.get('name')
    
    
    subject_id = data.get('subject_id')

    if not name:
        return jsonify({'error': 'Chapter name is required'}), 400

    chapter = Chapter.query.get_or_404(chapter_id)
    chapter.name = name

   
    if subject_id:
        chapter.subject_id = subject_id

    db.session.commit()

    return jsonify({
        'message': 'Chapter updated',
        'chapter': {
            'id': chapter.id,
            'name': chapter.name,
            'subject_id': chapter.subject_id
        }
    })


@admin_bp.route('/chapters/<int:chapter_id>', methods=['DELETE'])
@jwt_required()
def delete_chapter(chapter_id):
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    chapter = Chapter.query.get_or_404(chapter_id)
    db.session.delete(chapter)
    db.session.commit()
    return jsonify({'message': 'Chapter deleted'})
#---------------------------------- QUIZ ----------------------------
@admin_bp.route('/quizzes', methods=['POST'])
@jwt_required()
def create_quiz():
    
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    name = data.get('name')
    chapter_id = data.get('chapter_id')
    date_of_quiz_str = data.get('date_of_quiz')
    time_duration = data.get('time_duration')
    remarks = data.get('remarks')

    # Validate input fields
    if not all([name, chapter_id, date_of_quiz_str, time_duration]):
        return jsonify({'error': 'Missing required fields'}), 400

    # Validate chapter existence
    chapter = Chapter.query.get_or_404(chapter_id)

    # Parse date
    try:
        date_of_quiz = datetime.strptime(date_of_quiz_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    
    quiz = Quiz(
        name=name,
        chapter_id=chapter_id,
        subject_id=chapter.subject_id,
        date_of_quiz=date_of_quiz,
        time_duration=time_duration,
        remarks=remarks or ''
    )
    db.session.add(quiz)
    db.session.commit()

    # Send email notifications asynchronously
    from task import send_reminder_email
    users = User.query.all()

    for user in users:
        send_reminder_email.delay(
            to_email=user.email,
            subject="📝 New Quiz Available!",
            body=f"""
Hi {user.full_name},

A new quiz titled **{quiz.name}** has been added for the chapter "{chapter.name}".

📅 Date: {quiz.date_of_quiz}
⏱ Duration: {quiz.time_duration} minutes

Login to the QuizMaster portal and check it out!

- QuizMaster Team
""".strip()
        )

    return jsonify({'message': 'Quiz created', 'id': quiz.id}), 201





@admin_bp.route('/quizzes/<int:quiz_id>', methods=['PUT', 'OPTIONS'])
@jwt_required(optional=True)
def update_quiz(quiz_id):
    if request.method == 'OPTIONS':
        return '', 200

    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    name = data.get('name')
    chapter_id = data.get('chapter_id')
    date_of_quiz_str = data.get('date_of_quiz')
    time_duration = data.get('time_duration')
    remarks = data.get('remarks')

    if not all([name, chapter_id, date_of_quiz_str, time_duration]):
        return jsonify({'error': 'Missing required fields'}), 400

    quiz = Quiz.query.get_or_404(quiz_id)
    chapter = Chapter.query.get_or_404(chapter_id)

    try:
        quiz.date_of_quiz = datetime.strptime(date_of_quiz_str, "%Y-%m-%d").date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

    quiz.name = name
    quiz.chapter_id = chapter_id
    quiz.subject_id = chapter.subject_id
    quiz.time_duration = time_duration
    quiz.remarks = remarks or ''

    db.session.commit()
    return jsonify({'message': 'Quiz updated'})



@admin_bp.route('/quizzes', methods=['GET'])
@jwt_required()
def get_quizzes():
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    quizzes = Quiz.query.all()
    result = []
    for q in quizzes:
        result.append({
            'id': q.id,
            'name': q.name,
            'subject_id': q.subject_id,
            'subject_name': q.subject.name if q.subject else None,
            'chapter_id': q.chapter_id,
            'chapter_name': q.chapter.name if q.chapter else None,
            'date_of_quiz': q.date_of_quiz.isoformat() if q.date_of_quiz else None,
            'time_duration': q.time_duration,
            'remarks': q.remarks
        })

    return jsonify({'quizzes': result})

@admin_bp.route('/quizzes/<int:quiz_id>/questions', methods=['GET'])
@jwt_required()
def get_quiz_questions(quiz_id):
    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    quiz = Quiz.query.get_or_404(quiz_id)
    questions = quiz.questions 

    return jsonify([{
        'id': q.id,
        'text': q.question_text,
        'options': [opt.option_text for opt in q.options],
        'correct_option': next((i for i, opt in enumerate(q.options) if opt.is_correct), None)

    } for q in questions])

@admin_bp.route('/quizzes/<int:quiz_id>', methods=['GET', 'OPTIONS'])
@jwt_required(optional=True)
def get_quiz_by_id(quiz_id):
    if request.method == 'OPTIONS':
        return '', 200

    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    quiz = Quiz.query.get_or_404(quiz_id)
    return jsonify({
        'id': quiz.id,
        'name': quiz.name,
        'subject_id': quiz.subject_id,
        'chapter_id': quiz.chapter_id,
        'date_of_quiz': quiz.date_of_quiz.isoformat() if quiz.date_of_quiz else None,
        'time_duration': quiz.time_duration,
        'remarks': quiz.remarks
    })



@admin_bp.route('/quizzes/<int:quiz_id>/questions', methods=['POST', 'OPTIONS'])
@jwt_required(optional=True)
def add_question_to_quiz(quiz_id):
    if request.method == 'OPTIONS':
        return '', 200

    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    quiz = Quiz.query.get_or_404(quiz_id)
    data = request.get_json()

    question_text = data.get('text')
    options = data.get('options')
    correct_option_index = data.get('correct_option')

    if not question_text or not options or correct_option_index is None:
        return jsonify({'error': 'Missing fields'}), 400

    if correct_option_index < 0 or correct_option_index >= len(options):
        return jsonify({'error': 'Invalid correct option index'}), 400

    question = Question(question_text=question_text, quiz=quiz)

    for i, option_text in enumerate(options):
        is_correct = (i == correct_option_index)
        option = Option(option_text=option_text, is_correct=is_correct)
        question.options.append(option)

    db.session.add(question)
    db.session.commit()

    return jsonify({'message': 'Question added', 'id': question.id}), 201


@admin_bp.route('/questions/<int:question_id>', methods=['PUT', 'OPTIONS'])
@jwt_required(optional=True)
def update_question(question_id):
    if request.method == 'OPTIONS':
        return '', 200

    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    data = request.get_json()
    text = data.get('text')
    options = data.get('options')
    correct_option = data.get('correct_option')

    if not text or not options or correct_option is None:
        return jsonify({'error': 'Missing fields'}), 400

    question = Question.query.get_or_404(question_id)
    question.question_text = text
    question.options.clear()

    for i, opt_text in enumerate(options):
        is_correct = (i == correct_option)
        option = Option(option_text=opt_text, is_correct=is_correct)
        question.options.append(option)

    db.session.commit()
    return jsonify({'message': 'Question updated'})

@admin_bp.route('/questions/<int:question_id>', methods=['DELETE', 'OPTIONS'])
@jwt_required(optional=True)
def delete_question(question_id):
    if request.method == 'OPTIONS':
        return '', 200

    if not is_admin():
        return jsonify({'error': 'Unauthorized'}), 403

    question = Question.query.get_or_404(question_id)

    db.session.delete(question)
    db.session.commit()

    return jsonify({'message': 'Question deleted'})


@admin_bp.route('/quizzes/<int:quiz_id>', methods=['DELETE'])  
@jwt_required(optional=True)
def delete_quiz(quiz_id):
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return jsonify({"msg": "Quiz not found"}), 404

    try:
        db.session.delete(quiz)
        db.session.commit()
        return jsonify({"msg": f"Quiz {quiz_id} deleted successfully."}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "Failed to delete quiz", "error": str(e)}), 500
