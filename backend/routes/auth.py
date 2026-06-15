from flask import Blueprint, request, jsonify
from models import db, User
from extensions import bcrypt
from flask_jwt_extended import create_access_token
from datetime import datetime
import re
from flask_cors import cross_origin

auth_bp = Blueprint('auth', __name__)

def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

@auth_bp.route('/register', methods=['POST','OPTIONS'])
@cross_origin(origin='http://localhost:5173', supports_credentials=True)
def register():
    data = request.get_json()
    full_name = data.get('full_name')
    email = data.get('email')
    password = data.get('password')
    qualification = data.get('qualification')
    dob_str = data.get('dob')

    if not full_name or not email or not password:
        return jsonify({'message': 'Name, full name, email, and password are required'}), 400

    if not is_valid_email(email):
        return jsonify({'message': 'Invalid email format'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'message': 'User already exists'}), 409

    dob = None
    if dob_str:
        try:
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'message': 'Invalid date format. Use YYYY-MM-DD.'}), 400

    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

    user = User(
        full_name=full_name,
        email=email,
        password=hashed_password,
        qualification=qualification,
        dob=dob,
        is_admin=False
    )

    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User registered successfully'}), 201

@auth_bp.route('/login', methods=['POST','OPTIONS'])
@cross_origin(origin='http://localhost:5173', supports_credentials=True)
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({'message': 'Email and password are required'}), 400

        user = User.query.filter_by(email=email).first()
        if not user or not bcrypt.check_password_hash(user.password, password):
            return jsonify({'message': 'Invalid credentials'}), 401
        access_token = create_access_token(identity=str(user.id))
        return jsonify({'token': access_token, 'is_admin': user.is_admin}), 200
    except Exception as e:
        return jsonify({'message': 'Server error: ' + str(e)}), 500
