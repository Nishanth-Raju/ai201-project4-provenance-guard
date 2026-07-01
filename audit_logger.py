import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List

class AuditLogger:
    """Structured audit logging for all attribution decisions and appeals"""

    def __init__(self, log_file: str = 'audit.log'):
        self.log_file = Path(log_file)
        self._ensure_log_file()

    def _ensure_log_file(self):
        """Create log file if it doesn't exist"""
        if not self.log_file.exists():
            self.log_file.write_text('[]')

    def log_decision(self, content_id: str, creator_id: str, attribution: str,
                     confidence_score: float, signals: List[Dict],
                     transparency_label: str) -> None:
        """Log an attribution decision"""

        entry = {
            'type': 'attribution_decision',
            'timestamp': datetime.now().isoformat(),
            'content_id': content_id,
            'creator_id': creator_id,
            'attribution': attribution,
            'confidence_score': confidence_score,
            'signals': signals,
            'transparency_label': transparency_label,
            'event_id': f'decision_{content_id}_{int(datetime.now().timestamp() * 1000)}'
        }

        self._append_entry(entry)

    def log_appeal(self, content_id: str, creator_id: str, reasoning: str) -> None:
        """Log a content appeal"""

        entry = {
            'type': 'appeal_submitted',
            'timestamp': datetime.now().isoformat(),
            'content_id': content_id,
            'creator_id': creator_id,
            'reasoning': reasoning,
            'status': 'under_review',
            'event_id': f'appeal_{content_id}_{int(datetime.now().timestamp() * 1000)}'
        }

        self._append_entry(entry)

    def _append_entry(self, entry: Dict) -> None:
        """Append entry to log file"""
        try:
            # Read existing entries
            content = self.log_file.read_text()
            entries = json.loads(content) if content.strip() else []

            # Append new entry
            entries.append(entry)

            # Write back to file
            self.log_file.write_text(json.dumps(entries, indent=2))
        except Exception as e:
            print(f"Error appending to audit log: {e}")

    def get_log_entries(self, limit: int = 10) -> List[Dict]:
        """Retrieve the most recent log entries"""
        try:
            content = self.log_file.read_text()
            entries = json.loads(content) if content.strip() else []

            # Return the most recent entries (last 'limit' entries)
            return entries[-limit:] if limit else entries
        except Exception as e:
            print(f"Error reading audit log: {e}")
            return []

    def get_entries_for_content(self, content_id: str) -> List[Dict]:
        """Retrieve all audit entries for a specific content"""
        try:
            content = self.log_file.read_text()
            entries = json.loads(content) if content.strip() else []

            return [e for e in entries if e.get('content_id') == content_id]
        except Exception as e:
            print(f"Error reading audit log: {e}")
            return []

    def clear_log(self) -> None:
        """Clear the audit log (for testing only)"""
        self.log_file.write_text('[]')
