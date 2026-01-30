"""
GitHub Webhook Receiver
Receives GitHub events and stores them in MongoDB with a real-time UI.
"""

import os
import hmac
import hashlib
from datetime import datetime
from flask import Flask, request, jsonify, render_template, abort
from pymongo import MongoClient
from dotenv import load_dotenv
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'default-secret-key')

# Webhook signature verification
WEBHOOK_SECRET = os.getenv('GITHUB_WEBHOOK_SECRET', '')

def verify_signature(payload_body, signature_header):
    """Verify webhook is from GitHub using HMAC-SHA256."""
    if not WEBHOOK_SECRET:
        return True  # Skip if no secret configured
    
    if not signature_header or not signature_header.startswith('sha256='):
        return False
    
    expected = signature_header[7:]
    computed = hmac.new(
        WEBHOOK_SECRET.encode('utf-8'),
        payload_body,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(computed, expected)

# Rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://",
)

# MongoDB setup
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/github_webhooks')

try:
    client = MongoClient(MONGO_URI)
    db = client.get_database()
    events_collection = db.events
    print("Connected to MongoDB!")
except Exception as e:
    print(f"MongoDB connection failed: {e}")
    events_collection = None


@app.route('/webhook', methods=['POST'])
@limiter.limit("100 per hour")
def webhook():
    """Handle incoming GitHub webhook events."""
    if events_collection is None:
        return jsonify({'error': 'Database unavailable'}), 500
    
    # Verify signature
    signature = request.headers.get('X-Hub-Signature-256', '')
    if not verify_signature(request.data, signature):
        return jsonify({'error': 'Invalid signature'}), 403
    
    try:
        payload = request.json
        if not payload:
            return jsonify({'error': 'No payload'}), 400
        
        event_type = request.headers.get('X-GitHub-Event', 'unknown')
        
        # Respond to ping
        if event_type == 'ping':
            return jsonify({'status': 'pong'}), 200
        
        event_data = None
        
        # Handle push
        if event_type == 'push':
            ref = payload.get('ref', '')
            branch = ref.replace('refs/heads/', '') if ref.startswith('refs/heads/') else ref
            author = payload.get('pusher', {}).get('name', 'Unknown')
            
            event_data = {
                'action': 'push',
                'author': author,
                'branch': branch,
                'from_branch': None,
                'to_branch': None,
                'timestamp': datetime.utcnow().isoformat() + 'Z'
            }
        
        # Handle pull request
        elif event_type == 'pull_request':
            action = payload.get('action', '')
            pr = payload.get('pull_request', {})
            author = pr.get('user', {}).get('login', 'Unknown')
            from_branch = pr.get('head', {}).get('ref', 'unknown')
            to_branch = pr.get('base', {}).get('ref', 'unknown')
            
            # Merge event
            if action == 'closed' and pr.get('merged', False):
                merge_author = pr.get('merged_by', {}).get('login', author)
                event_data = {
                    'action': 'merge',
                    'author': merge_author,
                    'branch': None,
                    'from_branch': from_branch,
                    'to_branch': to_branch,
                    'timestamp': datetime.utcnow().isoformat() + 'Z'
                }
            
            # New PR
            elif action == 'opened':
                event_data = {
                    'action': 'pull_request',
                    'author': author,
                    'branch': None,
                    'from_branch': from_branch,
                    'to_branch': to_branch,
                    'timestamp': datetime.utcnow().isoformat() + 'Z'
                }
        
        # Save to DB
        if event_data:
            events_collection.insert_one(event_data)
            return jsonify({'status': 'success', 'event': event_data['action']}), 200
        
        return jsonify({'status': 'ignored', 'event': event_type}), 200
    
    except Exception as e:
        print(f"Webhook error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')


@app.route('/events')
@limiter.limit("30 per minute")
def get_events():
    """Return all events as JSON (newest first)."""
    if events_collection is None:
        return jsonify({'error': 'Database unavailable'}), 500
    
    try:
        events = list(events_collection.find({}, {'_id': 0}).sort('timestamp', -1))
        return jsonify(events), 200
    except Exception as e:
        print(f"Events error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/health')
def health():
    """Health check."""
    return jsonify({'status': 'healthy'}), 200


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() in ('true', '1', 'yes')
    app.run(host='0.0.0.0', port=port, debug=debug)
