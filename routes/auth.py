from flask import Blueprint, request, jsonify, session
from functools import wraps
import os

auth_bp = Blueprint('auth', __name__)

# Simple in-memory user storage (in production, use a proper database)
users = {
    'admin': {
        'password': 'admin123',  # In production, use hashed passwords
        'role': 'admin'
    },
    'staff': {
        'password': 'staff123',
        'role': 'staff'
    }
}

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            return jsonify({'error': 'Admin privileges required'}), 403
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    user = users.get(username)
    if user and user['password'] == password:
        session['user_id'] = username
        session['role'] = user['role']
        return jsonify({
            'message': 'Login successful',
            'user': {
                'username': username,
                'role': user['role']
            }
        })
    
    return jsonify({'error': 'Invalid credentials'}), 401

@auth_bp.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logout successful'})

@auth_bp.route('/api/user', methods=['GET'])
def get_current_user():
    if 'user_id' in session:
        return jsonify({
            'username': session['user_id'],
            'role': session.get('role')
        })
    return jsonify({'error': 'Not authenticated'}), 401