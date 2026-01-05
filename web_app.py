"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  MDChainGuard - Web Application                                              ║
║  Flask REST API with WebSocket support for real-time updates                 ║
║                                                                              ║
║  Copyright © 2026 MD ABU SHALEM ALAM                                         ║
║  Website: https://abushalem.site                                             ║
║                                                                              ║
║  ALL RIGHTS RESERVED - Unauthorized copying is strictly prohibited           ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""
__author__ = "MD ABU SHALEM ALAM"
__website__ = "https://abushalem.site"
__copyright__ = "Copyright © 2026 MD ABU SHALEM ALAM. All Rights Reserved."

from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import json
import os
import threading
import time
from datetime import datetime
from blockchain_security_tool import (
    BlockchainSecurityTool,
    CryptographicTools,
    VulnerabilityType
)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'blockchain_security_secret_key'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global tool instance
tool = None
crypto = CryptographicTools()

def init_tool():
    """Initialize the blockchain security tool"""
    global tool
    if tool is None:
        tool = BlockchainSecurityTool(difficulty=3)
    return tool

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    """Get system status"""
    t = init_tool()
    chain_info = t.blockchain.get_chain_info()
    
    return jsonify({
        'status': 'online',
        'blockchain': {
            'length': chain_info['length'],
            'difficulty': chain_info['difficulty'],
            'is_valid': chain_info['is_valid'],
            'latest_block': chain_info['latest_block']
        },
        'timestamp': time.time()
    })

@app.route('/api/blockchain/info')
def blockchain_info():
    """Get detailed blockchain information"""
    t = init_tool()
    chain_info = t.blockchain.get_chain_info()
    
    blocks = []
    for block in t.blockchain.chain[-10:]:  # Last 10 blocks
        blocks.append({
            'index': block.index,
            'timestamp': block.timestamp,
            'hash': block.hash,
            'previous_hash': block.previous_hash,
            'nonce': block.nonce,
            'data': block.data
        })
    
    return jsonify({
        'info': chain_info,
        'recent_blocks': blocks
    })

@app.route('/api/blockchain/validate')
def validate_blockchain():
    """Validate blockchain integrity"""
    t = init_tool()
    is_valid, error = t.blockchain.is_chain_valid()
    
    return jsonify({
        'is_valid': is_valid,
        'error': error,
        'chain_length': len(t.blockchain.chain)
    })

@app.route('/api/blockchain/mine', methods=['POST'])
def mine_block():
    """Mine a new block"""
    t = init_tool()
    data = request.json
    
    # Mine block in background and emit progress
    def mine_with_progress():
        start_time = time.time()
        block = t.blockchain.add_block(data)
        mining_time = time.time() - start_time
        
        socketio.emit('block_mined', {
            'block': {
                'index': block.index,
                'hash': block.hash,
                'nonce': block.nonce,
                'timestamp': block.timestamp
            },
            'mining_time': mining_time
        })
    
    thread = threading.Thread(target=mine_with_progress)
    thread.start()
    
    return jsonify({'status': 'mining_started'})

@app.route('/api/contract/analyze', methods=['POST'])
def analyze_contract():
    """Analyze smart contract for vulnerabilities"""
    t = init_tool()
    data = request.json
    
    if 'code' in data:
        # Analyze code directly
        alerts = t.contract_analyzer.analyze_contract(data['code'])
    elif 'file' in data:
        # Analyze file
        filepath = data['file']
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                code = f.read()
            alerts = t.contract_analyzer.analyze_contract(code)
        else:
            return jsonify({'error': 'File not found'}), 404
    else:
        return jsonify({'error': 'No code or file provided'}), 400
    
    # Store alerts
    for alert in alerts:
        t.database.store_alert(alert)
    
    # Format response
    alerts_data = []
    for alert in alerts:
        alerts_data.append({
            'type': alert.alert_type,
            'severity': alert.severity,
            'description': alert.description,
            'timestamp': alert.timestamp,
            'details': alert.details
        })
    
    # Group by severity
    by_severity = {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
    for alert in alerts:
        by_severity[alert.severity] += 1
    
    return jsonify({
        'total_issues': len(alerts),
        'by_severity': by_severity,
        'alerts': alerts_data
    })

@app.route('/api/file/register', methods=['POST'])
def register_file():
    """Register file for integrity monitoring"""
    t = init_tool()
    data = request.json
    filepath = data.get('filepath')
    
    if not filepath or not os.path.exists(filepath):
        return jsonify({'error': 'Invalid file path'}), 400
    
    file_hash = t.file_monitor.register_file(filepath)
    
    return jsonify({
        'status': 'registered',
        'filepath': filepath,
        'hash': file_hash
    })

@app.route('/api/file/verify', methods=['POST'])
def verify_file():
    """Verify file integrity"""
    t = init_tool()
    data = request.json
    filepath = data.get('filepath')
    
    if not filepath:
        return jsonify({'error': 'No filepath provided'}), 400
    
    is_valid, message = t.file_monitor.verify_file(filepath)
    
    return jsonify({
        'is_valid': is_valid,
        'message': message,
        'filepath': filepath
    })

@app.route('/api/transaction/create', methods=['POST'])
def create_transaction():
    """Create and analyze transaction"""
    t = init_tool()
    data = request.json
    
    sender = data.get('sender') or crypto.generate_address()
    receiver = data.get('receiver') or crypto.generate_address()
    amount = float(data.get('amount', 0))
    
    result = t.create_transaction(sender, receiver, amount)
    
    # Emit real-time update
    socketio.emit('transaction_created', {
        'tx_hash': result['transaction']['tx_hash'],
        'amount': amount,
        'alerts': len(result['alerts'])
    })
    
    return jsonify({
        'transaction': result['transaction'],
        'block_hash': result['block_hash'],
        'alerts': [
            {
                'type': alert['alert_type'],
                'severity': alert['severity'],
                'description': alert['description']
            }
            for alert in result['alerts']
        ]
    })

@app.route('/api/alerts')
def get_alerts():
    """Get security alerts"""
    t = init_tool()
    severity = request.args.get('severity')
    limit = int(request.args.get('limit', 50))
    
    alerts = t.database.get_alerts(severity=severity, limit=limit)
    
    return jsonify({
        'total': len(alerts),
        'alerts': alerts
    })

@app.route('/api/crypto/hash', methods=['POST'])
def hash_data():
    """Hash data using specified algorithm"""
    data = request.json
    text = data.get('text', '')
    algorithm = data.get('algorithm', 'sha256')
    
    try:
        result = crypto.hash_data(text, algorithm)
        return jsonify({
            'algorithm': algorithm,
            'input': text,
            'hash': result
        })
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/crypto/address')
def generate_address():
    """Generate blockchain address"""
    address = crypto.generate_address()
    return jsonify({'address': address})

@app.route('/api/crypto/merkle', methods=['POST'])
def merkle_root():
    """Calculate Merkle root"""
    data = request.json
    transactions = data.get('transactions', [])
    
    if not transactions:
        return jsonify({'error': 'No transactions provided'}), 400
    
    root = crypto.merkle_root(transactions)
    return jsonify({
        'transactions': transactions,
        'merkle_root': root
    })

@app.route('/api/report/security')
def security_report():
    """Generate security report"""
    t = init_tool()
    report = t.generate_security_report()
    
    # Also get structured data
    chain_info = t.blockchain.get_chain_info()
    alerts = t.database.get_alerts(limit=10)
    
    return jsonify({
        'report_text': report,
        'blockchain': chain_info,
        'recent_alerts': alerts,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/export/blockchain')
def export_blockchain():
    """Export blockchain to JSON"""
    t = init_tool()
    export_file = f"blockchain_export_{int(time.time())}.json"
    t.export_blockchain(export_file)
    
    return send_file(export_file, as_attachment=True)

@app.route('/api/stats')
def get_stats():
    """Get comprehensive statistics"""
    t = init_tool()
    
    # Blockchain stats
    chain_info = t.blockchain.get_chain_info()
    
    # Alert stats
    all_alerts = t.database.get_alerts(limit=1000)
    alert_counts = {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
    for alert in all_alerts:
        alert_counts[alert['severity']] += 1
    
    # File registry stats
    file_count = len(t.file_monitor.file_registry)
    
    return jsonify({
        'blockchain': {
            'blocks': chain_info['length'],
            'difficulty': chain_info['difficulty'],
            'is_valid': chain_info['is_valid']
        },
        'alerts': {
            'total': len(all_alerts),
            'by_severity': alert_counts
        },
        'files_monitored': file_count,
        'timestamp': time.time()
    })

# WebSocket events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    emit('connected', {'status': 'connected', 'timestamp': time.time()})

@socketio.on('subscribe_updates')
def handle_subscribe():
    """Subscribe to real-time updates"""
    emit('subscribed', {'status': 'subscribed'})

# Background task for real-time updates
def background_updates():
    """Send periodic updates to connected clients"""
    while True:
        time.sleep(5)
        t = init_tool()
        chain_info = t.blockchain.get_chain_info()
        
        socketio.emit('status_update', {
            'blockchain_length': chain_info['length'],
            'is_valid': chain_info['is_valid'],
            'timestamp': time.time()
        })

if __name__ == '__main__':
    # Start background updates
    update_thread = threading.Thread(target=background_updates, daemon=True)
    update_thread.start()
    
    # Run app
    print("="*80)
    print("  MDChainGuard - Web Interface")
    print("="*80)
    print("  © 2026 MD ABU SHALEM ALAM | https://abushalem.site")
    print("  ALL RIGHTS RESERVED - Unauthorized copying prohibited")
    print("="*80)
    print("\n  Starting web server...")
    print("  Access: http://localhost:5000")
    print("\n  Press Ctrl+C to stop")
    print("="*80 + "\n")
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
