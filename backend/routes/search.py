from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import User, Subject, Quiz


search_bp = Blueprint('search', __name__)

@search_bp.route('/search', methods=['GET'])
@jwt_required(optional=True)   
def search():
    keyword = request.args.get('q', '').lower()
    users = User.query.filter(User.full_name.ilike(f'%{keyword}%')).all()
    subjects = Subject.query.filter(Subject.name.ilike(f'%{keyword}%')).all()
    quizzes = Quiz.query.join(Subject).filter(Subject.name.ilike(f'%{keyword}%')).all()

    return jsonify({
        'users': [{'id': u.id, 'email': u.email} for u in users],
        'subjects': [{'id': s.id, 'name': s.name} for s in subjects],
        'quizzes': [{'id': q.id, 'date': q.date_of_quiz} for q in quizzes]
    })
