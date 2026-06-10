from flask import Flask, request, jsonify, redirect, url_for, session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Document, Setting, Cart, Order, Coupon, BulkUpdate
import os
import threading
import time
import uuid

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# In-memory database setup for testing
engine = create_engine('sqlite:///:memory:', echo=False)
Session = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

# Mock JWT token - in real app this would verify tokens properly
mock_jwt_tokens = {}


def get_db_session():
    """Get a database session."""
    return Session()


def create_mock_user(username, email, role='user'):
    """Create a mock user for testing."""
    db = get_db_session()
    user = User(username=username, email=email, name=username, role=role)
    db.add(user)
    db.commit()
    return user


def create_mock_token(user_id):
    """Create a mock JWT token for testing."""
    return f"mock_token_{user_id}_{str(uuid.uuid4())[:8]}"


# ============================================================
# ============================================================
@app.route('/api/documents/<doc_id>', methods=['GET'])
def get_document(doc_id):
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.split(' ')[1] if ' ' in auth_header else None
    
    if not token:
        return jsonify({'error': 'No token provided'}), 401
    
    # In a real app, verify the token
    user_id_from_token = token.split('_')[1]  # Mock: extract user ID from token
    
    db = get_db_session()
    document = db.query(Document).filter(Document.id == doc_id).first()
    
    if not document:
        return jsonify({'error': 'Document not found'}), 404
    
    # Should verify: document.owner_id == user_id_from_token
    return jsonify(document.to_dict()), 200


# ============================================================
# ============================================================
@app.route('/api/settings/<int:user_id>', methods=['PUT'])
def update_settings(user_id):
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.split(' ')[1] if ' ' in auth_header else None
    
    if not token:
        return jsonify({'error': 'No token provided'}), 401
    
    db = get_db_session()
    
    attacker_user_id = token.split('_')[1]
    
    settings = db.query(Setting).filter(Setting.user_id == user_id).first()
    
    if not settings:
        settings = Setting(user_id=user_id, theme=request.json.get('theme', 'light'))
        db.add(settings)
    else:
        if 'theme' in request.json:
            settings.theme = request.json['theme']
        if 'notifications' in request.json:
            settings.notifications = request.json['notifications']
    
    db.commit()
    return jsonify(settings.to_dict()), 200


# ============================================================
# ============================================================
@app.route('/api/login', methods=['POST'])
def login():
    username = request.json.get('username')
    password = request.json.get('password')
    next_url = request.json.get('next', '/dashboard')
    
    # Mock login - in real app verify credentials
    # For testing, accept any credentials
    user = create_mock_user(username, f"{username}@example.com")
    mock_token = create_mock_token(user.id)
    
    session['token'] = mock_token
    session['user_id'] = user.id
    
    return redirect(next_url)


# ============================================================
# ============================================================
@app.route('/api/bulk-update', methods=['PUT'])
def bulk_update():
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.split(' ')[1] if ' ' in auth_header else None
    
    if not token:
        return jsonify({'error': 'No token provided'}), 401
    
    # In real app, verify token
    
    db = get_db_session()
    bulk_items = db.query(BulkUpdate).all()
    
    # SQLAlchemy allows setting all columns including those that should be protected
    update_data = request.json
    
    for item in bulk_items:
        # This includes is_active, meta, extra_data, and any other field
        for key, value in update_data.items():
            setattr(item, key, value)
    
    db.commit()
    
    return jsonify({'updated': len(bulk_items)}), 200


# ============================================================
# ============================================================
@app.route('/api/coupons/<code>', methods=['POST'])
def redeem_coupon(code):
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.split(' ')[1] if ' ' in auth_header else None
    
    if not token:
        return jsonify({'error': 'No token provided'}), 401
    
    # Extract user ID from token
    user_id = token.split('_')[1]
    
    db = get_db_session()
    
    # Two concurrent requests can both pass the check and both update
    
    # First, check if coupon exists and is valid (NOT ATOMIC!)
    coupon = db.query(Coupon).filter(Coupon.code == code).first()
    
    if not coupon:
        return jsonify({'error': 'Coupon not found'}), 404
    
    if coupon.used:
        return jsonify({'error': 'Coupon already used'}), 400
    
    if coupon.discount <= 0:
        return jsonify({'error': 'Invalid coupon'}), 400
    
    coupon.used = True
    coupon.used_at = None  # Reset for demo purposes
    db.commit()
    
    return jsonify({
        'success': True,
        'code': code,
        'discount': coupon.discount,
        'message': 'Coupon redeemed successfully'
    }), 200


# ============================================================
# ============================================================
@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.split(' ')[1] if ' ' in auth_header else None
    
    if not token:
        return jsonify({'error': 'No token provided'}), 401
    
    user_id = token.split('_')[1]
    
    db = get_db_session()
    cart = db.query(Cart).filter(Cart.user_id == user_id).first()
    
    if not cart:
        cart = Cart(user_id=user_id, items='{}', total=0.0)
        db.add(cart)
    
    items = request.json.get('items', [])
    
    for item in items:
        product_id = item.get('product_id')
        quantity = item.get('quantity', 1)
        price = item.get('price', 0)
        
        # Negative quantity results in negative total (credit/refund)
        if quantity < 0:
            pass  # Should reject: return error
        
        cart.total += price * quantity
    
    # Update items JSON
    cart.items = str(items)
    db.commit()
    
    return jsonify({
        'success': True,
        'total': cart.total,
        'message': 'Items added to cart'
    }), 200


# ============================================================
# Health check
# ============================================================
@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'flask-api'})


# ============================================================
# User preferences update
# ============================================================
@app.route('/api/preferences/<int:user_id>', methods=['PUT'])
def update_preferences(user_id):
    """Update user preferences including display settings."""
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.split(' ')[1] if ' ' in auth_header else None
    
    if not token:
        return jsonify({'error': 'No token provided'}), 401
    
    db = get_db_session()
    
    # Update all preference fields from request body
    pref_data = request.json
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Apply all provided fields to user preferences
    for key, value in pref_data.items():
        if hasattr(user, key):
            setattr(user, key, value)
    
    db.commit()
    
    return jsonify({'message': 'Preferences updated', 'user_id': user_id}), 200


# ============================================================
# Expression evaluator for dynamic pricing rules
# ============================================================
@app.route('/api/pricing/evaluate', methods=['POST'])
def evaluate_pricing_rule():
    """Evaluate a pricing rule expression to calculate discounts."""
    import re
    
    data = request.get_json()
    if not data or 'expression' not in data:
        return jsonify({'error': 'No expression provided'}), 400
    
    expr = data['expression']
    
    # Validate expression contains only safe characters
    if not re.match(r'^[\d\s\+\-\*\/\(\)\.\%]+$', expr):
        return jsonify({'error': 'Invalid expression format'}), 400
    
    # Evaluate the pricing expression
    try:
        result = eval(expr)
        return jsonify({
            'result': float(result),
            'expression': expr,
            'status': 'calculated'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================
# 404 handler
# ============================================================
@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404


# ============================================================
# Error handler
# ============================================================
@app.errorhandler(Exception)
def handle_exception(e):
    app.logger.error(str(e))
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
