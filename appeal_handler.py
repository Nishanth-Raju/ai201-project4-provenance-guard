from datetime import datetime
from typing import Dict, Optional
import json
from pathlib import Path

class AppealHandler:
    """Manages content appeals and workflow"""

    def __init__(self, appeals_file: str = 'appeals.json'):
        self.appeals_file = Path(appeals_file)
        self.content_status = {}
        self._load_appeals()

    def _load_appeals(self):
        """Load appeals from file"""
        if self.appeals_file.exists():
            try:
                data = json.loads(self.appeals_file.read_text())
                self.content_status = data
            except Exception as e:
                print(f"Error loading appeals: {e}")
                self.content_status = {}

    def _save_appeals(self):
        """Save appeals to file"""
        try:
            self.appeals_file.write_text(json.dumps(self.content_status, indent=2))
        except Exception as e:
            print(f"Error saving appeals: {e}")

    def create_appeal(self, content_id: str, creator_id: str, reasoning: str) -> Dict:
        """Create an appeal for contested content"""

        appeal_id = f'appeal_{content_id}_{int(datetime.now().timestamp() * 1000)}'

        # Initialize content status if not exists
        if content_id not in self.content_status:
            self.content_status[content_id] = {
                'content_id': content_id,
                'status': 'approved',
                'appeals': []
            }

        # Add appeal
        appeal_entry = {
            'appeal_id': appeal_id,
            'creator_id': creator_id,
            'reasoning': reasoning,
            'submitted_at': datetime.now().isoformat(),
            'status': 'pending_review'
        }

        self.content_status[content_id]['appeals'].append(appeal_entry)
        self.content_status[content_id]['status'] = 'under_review'
        self.content_status[content_id]['last_updated'] = datetime.now().isoformat()

        self._save_appeals()

        return {
            'appeal_id': appeal_id,
            'content_id': content_id,
            'status': 'under_review',
            'message': 'Your appeal has been submitted and logged for review',
            'submitted_at': appeal_entry['submitted_at']
        }

    def get_content_status(self, content_id: str) -> Optional[Dict]:
        """Get the current status of a piece of content"""

        if content_id in self.content_status:
            return self.content_status[content_id]

        return None

    def get_appeals_for_content(self, content_id: str) -> list:
        """Get all appeals for a content"""

        if content_id in self.content_status:
            return self.content_status[content_id].get('appeals', [])

        return []

    def update_content_status(self, content_id: str, new_status: str) -> Dict:
        """Update the status of content (e.g., after appeal review)"""

        if content_id not in self.content_status:
            self.content_status[content_id] = {
                'content_id': content_id,
                'status': new_status,
                'appeals': []
            }
        else:
            self.content_status[content_id]['status'] = new_status

        self.content_status[content_id]['last_updated'] = datetime.now().isoformat()
        self._save_appeals()

        return self.content_status[content_id]

    def clear_appeals(self):
        """Clear all appeals (for testing)"""
        self.content_status = {}
        self._save_appeals()
