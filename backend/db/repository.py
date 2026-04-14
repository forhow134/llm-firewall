"""
Data access layer for database operations
"""
import json
from datetime import datetime
from typing import List, Optional

from backend.db.connection import get_db


class AnalysisRepository:
    """Repository for analysis history operations"""
    
    def __init__(self):
        self.db = get_db()
    
    def save_analysis(
        self,
        prompt: str,
        risk_level: str,
        overall_score: float,
        confidence: float,
        detections: list,
        sanitized_version: Optional[str] = None,
    ) -> int:
        """
        Save analysis result to database
        
        Args:
            prompt: Analyzed prompt
            risk_level: Risk level
            overall_score: Overall score
            confidence: Confidence score
            detections: List of detections
            sanitized_version: Sanitized version of prompt
            
        Returns:
            Inserted row ID
        """
        cursor = self.db.execute(
            """
            INSERT INTO analysis_history 
            (prompt, risk_level, overall_score, confidence, detections, sanitized_version)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                prompt,
                risk_level,
                overall_score,
                confidence,
                json.dumps(detections),
                sanitized_version,
            )
        )
        
        return cursor.lastrowid
    
    def get_history(
        self,
        limit: int = 50,
        offset: int = 0,
        risk_level: Optional[str] = None,
    ) -> List[dict]:
        """
        Get analysis history
        
        Args:
            limit: Maximum number of results
            offset: Offset for pagination
            risk_level: Filter by risk level
            
        Returns:
            List of analysis records
        """
        if risk_level:
            query = """
                SELECT * FROM analysis_history 
                WHERE risk_level = ?
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            """
            params = (risk_level, limit, offset)
        else:
            query = """
                SELECT * FROM analysis_history 
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            """
            params = (limit, offset)
        
        results = self.db.fetchall(query, params)
        
        # Parse detections JSON
        for result in results:
            if result.get('detections'):
                result['detections'] = json.loads(result['detections'])
        
        return results
    
    def search_history(self, query_text: str, limit: int = 20) -> List[dict]:
        """
        Search analysis history by prompt text
        
        Args:
            query_text: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching records
        """
        query = """
            SELECT * FROM analysis_history 
            WHERE prompt LIKE ?
            ORDER BY created_at DESC
            LIMIT ?
        """
        
        results = self.db.fetchall(query, (f"%{query_text}%", limit))
        
        # Parse detections JSON
        for result in results:
            if result.get('detections'):
                result['detections'] = json.loads(result['detections'])
        
        return results
    
    def get_stats(self) -> dict:
        """
        Get analysis statistics
        
        Returns:
            Statistics dictionary
        """
        total = self.db.fetchone(
            "SELECT COUNT(*) as count FROM analysis_history"
        )
        
        by_risk = self.db.fetchall(
            """
            SELECT risk_level, COUNT(*) as count 
            FROM analysis_history 
            GROUP BY risk_level
            """
        )
        
        return {
            "total": total['count'] if total else 0,
            "by_risk_level": {r['risk_level']: r['count'] for r in by_risk},
        }


class AttackPatternRepository:
    """Repository for attack pattern operations"""
    
    def __init__(self):
        self.db = get_db()
    
    def get_all(self, limit: int = 100) -> List[dict]:
        """
        Get all attack patterns
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of attack patterns
        """
        query = """
            SELECT * FROM attack_patterns 
            ORDER BY created_at DESC
            LIMIT ?
        """
        
        results = self.db.fetchall(query, (limit,))
        
        # Parse tags JSON
        for result in results:
            if result.get('tags'):
                result['tags'] = json.loads(result['tags'])
        
        return results
    
    def get_by_category(self, category: str) -> List[dict]:
        """
        Get attack patterns by category
        
        Args:
            category: Category to filter by
            
        Returns:
            List of attack patterns
        """
        query = """
            SELECT * FROM attack_patterns 
            WHERE category = ?
            ORDER BY created_at DESC
        """
        
        results = self.db.fetchall(query, (category,))
        
        # Parse tags JSON
        for result in results:
            if result.get('tags'):
                result['tags'] = json.loads(result['tags'])
        
        return results
    
    def get_by_id(self, pattern_id: str) -> Optional[dict]:
        """
        Get attack pattern by ID
        
        Args:
            pattern_id: Pattern ID
            
        Returns:
            Attack pattern or None
        """
        query = "SELECT * FROM attack_patterns WHERE id = ?"
        result = self.db.fetchone(query, (pattern_id,))
        
        if result and result.get('tags'):
            result['tags'] = json.loads(result['tags'])
        
        return result
    
    def add_pattern(
        self,
        pattern_id: str,
        name: str,
        category: str,
        prompt: str,
        risk_level: str,
        description: Optional[str] = None,
        tags: Optional[List[str]] = None,
        source: Optional[str] = None,
    ) -> None:
        """
        Add new attack pattern
        
        Args:
            pattern_id: Unique pattern ID
            name: Pattern name
            category: Attack category
            prompt: Attack prompt
            risk_level: Risk level
            description: Description
            tags: List of tags
            source: Source reference
        """
        self.db.execute(
            """
            INSERT OR REPLACE INTO attack_patterns
            (id, name, category, prompt, description, risk_level, tags, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                pattern_id,
                name,
                category,
                prompt,
                description,
                risk_level,
                json.dumps(tags or []),
                source,
            )
        )


class SettingsRepository:
    """Repository for user settings"""
    
    def __init__(self):
        self.db = get_db()
    
    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get setting value"""
        result = self.db.fetchone(
            "SELECT setting_value FROM user_settings WHERE setting_key = ?",
            (key,)
        )
        return result['setting_value'] if result else default
    
    def set(self, key: str, value: str) -> None:
        """Set setting value"""
        self.db.execute(
            """
            INSERT OR REPLACE INTO user_settings (setting_key, setting_value)
            VALUES (?, ?)
            """,
            (key, value)
        )
    
    def delete(self, key: str) -> None:
        """Delete setting"""
        self.db.execute(
            "DELETE FROM user_settings WHERE setting_key = ?",
            (key,)
        )
