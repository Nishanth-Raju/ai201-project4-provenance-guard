import os
import json
from datetime import datetime
from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from detection_pipeline import DetectionPipeline
from appeal_handler import AppealHandler
from audit_logger import AuditLogger

app = Flask(__name__)

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

detection_pipeline = DetectionPipeline()
appeal_handler = AppealHandler()
audit_logger = AuditLogger()


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'}), 200


@app.route('/submit', methods=['POST'])
@limiter.limit("10 per minute")
def submit_content():
    try:
        data = request.get_json()

        if not data or 'content' not in data:
            return jsonify({'error': 'Content field is required'}), 400

        content = data['content'].strip()
        creator_id = data.get('creator_id', 'anonymous')
        content_id = data.get('content_id', f'content_{int(datetime.now().timestamp() * 1000)}')

        if not content:
            return jsonify({'error': 'Content cannot be empty'}), 400

        if len(content) > 10000:
            return jsonify({'error': 'Content exceeds maximum length of 10000 characters'}), 400

        # Run detection pipeline
        detection_result = detection_pipeline.analyze(content)

        # Create response
        response = {
            'content_id': content_id,
            'creator_id': creator_id,
            'attribution': detection_result['attribution'],
            'confidence_score': detection_result['confidence_score'],
            'confidence_level': detection_result['confidence_level'],
            'transparency_label': detection_result['transparency_label'],
            'signals': detection_result['signals'],
            'timestamp': datetime.now().isoformat(),
            'status': 'approved'
        }

        # Log to audit log
        audit_logger.log_decision(
            content_id=content_id,
            creator_id=creator_id,
            attribution=detection_result['attribution'],
            confidence_score=detection_result['confidence_score'],
            signals=detection_result['signals'],
            transparency_label=detection_result['transparency_label']
        )

        return jsonify(response), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/appeal', methods=['POST'])
@limiter.limit("5 per hour")
def submit_appeal():
    try:
        data = request.get_json()

        if not data or 'content_id' not in data:
            return jsonify({'error': 'Content ID is required'}), 400

        content_id = data['content_id']
        creator_id = data.get('creator_id', 'anonymous')
        reasoning = data.get('reasoning', '')

        if not reasoning:
            return jsonify({'error': 'Appeal reasoning is required'}), 400

        # Process appeal
        appeal_result = appeal_handler.create_appeal(
            content_id=content_id,
            creator_id=creator_id,
            reasoning=reasoning
        )

        # Log appeal to audit log
        audit_logger.log_appeal(
            content_id=content_id,
            creator_id=creator_id,
            reasoning=reasoning
        )

        return jsonify(appeal_result), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/log', methods=['GET'])
def get_audit_log():
    try:
        limit = request.args.get('limit', 10, type=int)
        log_entries = audit_logger.get_log_entries(limit)
        return jsonify({'entries': log_entries, 'total': len(log_entries)}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/status/<content_id>', methods=['GET'])
def get_content_status(content_id):
    try:
        status = appeal_handler.get_content_status(content_id)
        if status:
            return jsonify(status), 200
        return jsonify({'error': 'Content not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
