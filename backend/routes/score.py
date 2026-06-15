from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import Score, Quiz

score_bp = Blueprint('score', __name__)

@score_bp.route('/scores', methods=['GET'])
@jwt_required()
def get_scores():
    user_id = get_jwt_identity()['id']
    scores = Score.query.filter_by(user_id=user_id).all()
    return jsonify([
        {
            'quiz_id': s.quiz_id,
            'score': s.total_scored,
            'date': s.time_stamp_of_attempt.strftime('%Y-%m-%d %H:%M:%S')
        } for s in scores
    ])
