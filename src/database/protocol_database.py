"""
Clinical Trial Protocol Database Management
Stores and retrieves historical protocol data for the generator agent
"""

import sqlite3
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path
import os

logger = logging.getLogger(__name__)

class ProtocolDatabase:
    """Database for storing and retrieving historical clinical trial protocols"""
    
    def __init__(self, db_path: str = "protocol_database.db"):
        self.db_path = db_path
        self.conn = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize the database with required tables"""
        
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # Enable dict-like access
            
            # Create main protocols table
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS protocols (
                    protocol_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    sponsor TEXT,
                    phase TEXT,
                    indication TEXT,
                    study_type TEXT,
                    sample_size INTEGER,
                    duration_months INTEGER,
                    primary_endpoint TEXT,
                    secondary_endpoints TEXT,
                    inclusion_criteria TEXT,
                    exclusion_criteria TEXT,
                    study_design TEXT,
                    success_rate REAL,
                    amendment_count INTEGER,
                    enrollment_rate REAL,
                    cost_per_patient REAL,
                    regulatory_approval TEXT,
                    completion_status TEXT,
                    key_learnings TEXT,
                    raw_data TEXT,
                    created_date TEXT,
                    last_updated TEXT
                )
            """)
            
            # Create endpoints table
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS endpoints (
                    endpoint_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    protocol_id TEXT,
                    endpoint_name TEXT,
                    endpoint_type TEXT,
                    description TEXT,
                    timepoint TEXT,
                    measurement_method TEXT,
                    success_achieved BOOLEAN,
                    FOREIGN KEY (protocol_id) REFERENCES protocols (protocol_id)
                )
            """)
            
            # Create inclusion/exclusion criteria table
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS criteria (
                    criteria_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    protocol_id TEXT,
                    criteria_type TEXT,
                    criteria_text TEXT,
                    rationale TEXT,
                    measurement_method TEXT,
                    enrollment_impact REAL,
                    FOREIGN KEY (protocol_id) REFERENCES protocols (protocol_id)
                )
            """)
            
            # Create amendments table
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS amendments (
                    amendment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    protocol_id TEXT,
                    amendment_number INTEGER,
                    amendment_date TEXT,
                    reason TEXT,
                    impact_area TEXT,
                    cost_impact REAL,
                    timeline_impact_days INTEGER,
                    description TEXT,
                    FOREIGN KEY (protocol_id) REFERENCES protocols (protocol_id)
                )
            """)
            
            # Create success factors table
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS success_factors (
                    factor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    protocol_id TEXT,
                    factor_category TEXT,
                    factor_description TEXT,
                    importance_score REAL,
                    FOREIGN KEY (protocol_id) REFERENCES protocols (protocol_id)
                )
            """)
            
            # Create indexes for better performance
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_indication ON protocols(indication)")
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_phase ON protocols(phase)")
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_success_rate ON protocols(success_rate)")
            self.conn.execute("CREATE INDEX IF NOT EXISTS idx_amendment_count ON protocols(amendment_count)")
            
            self.conn.commit()
            logger.info("Protocol database initialized successfully")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {str(e)}")
            raise
    
    def add_protocol(self, protocol_data: Dict[str, Any]) -> bool:
        """Add a new protocol to the database"""
        
        try:
            # Insert main protocol data
            self.conn.execute("""
                INSERT OR REPLACE INTO protocols (
                    protocol_id, title, sponsor, phase, indication, study_type,
                    sample_size, duration_months, primary_endpoint, secondary_endpoints,
                    inclusion_criteria, exclusion_criteria, study_design,
                    success_rate, amendment_count, enrollment_rate, cost_per_patient,
                    regulatory_approval, completion_status, key_learnings, raw_data,
                    created_date, last_updated
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                protocol_data.get('protocol_id'),
                protocol_data.get('title'),
                protocol_data.get('sponsor'),
                protocol_data.get('phase'),
                protocol_data.get('indication'),
                protocol_data.get('study_type'),
                protocol_data.get('sample_size'),
                protocol_data.get('duration_months'),
                protocol_data.get('primary_endpoint'),
                json.dumps(protocol_data.get('secondary_endpoints', [])),
                json.dumps(protocol_data.get('inclusion_criteria', [])),
                json.dumps(protocol_data.get('exclusion_criteria', [])),
                json.dumps(protocol_data.get('study_design', {})),
                protocol_data.get('success_rate'),
                protocol_data.get('amendment_count'),
                protocol_data.get('enrollment_rate'),
                protocol_data.get('cost_per_patient'),
                protocol_data.get('regulatory_approval'),
                protocol_data.get('completion_status'),
                json.dumps(protocol_data.get('key_learnings', [])),
                json.dumps(protocol_data.get('raw_data', {})),
                datetime.now().isoformat(),
                datetime.now().isoformat()
            ))
            
            protocol_id = protocol_data.get('protocol_id')
            
            # Insert endpoints
            endpoints = protocol_data.get('endpoints', [])
            for endpoint in endpoints:
                self.conn.execute("""
                    INSERT INTO endpoints (
                        protocol_id, endpoint_name, endpoint_type, description,
                        timepoint, measurement_method, success_achieved
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    protocol_id,
                    endpoint.get('name'),
                    endpoint.get('type'),
                    endpoint.get('description'),
                    endpoint.get('timepoint'),
                    endpoint.get('measurement_method'),
                    endpoint.get('success_achieved', True)
                ))
            
            # Insert criteria
            all_criteria = []
            if 'inclusion_criteria' in protocol_data:
                for criteria in protocol_data['inclusion_criteria']:
                    all_criteria.append(('inclusion', criteria))
            if 'exclusion_criteria' in protocol_data:
                for criteria in protocol_data['exclusion_criteria']:
                    all_criteria.append(('exclusion', criteria))
            
            for criteria_type, criteria_text in all_criteria:
                self.conn.execute("""
                    INSERT INTO criteria (
                        protocol_id, criteria_type, criteria_text, rationale,
                        measurement_method, enrollment_impact
                    ) VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    protocol_id,
                    criteria_type,
                    criteria_text if isinstance(criteria_text, str) else criteria_text.get('text', ''),
                    criteria_text.get('rationale', '') if isinstance(criteria_text, dict) else '',
                    criteria_text.get('measurement_method', '') if isinstance(criteria_text, dict) else '',
                    criteria_text.get('enrollment_impact', 0.0) if isinstance(criteria_text, dict) else 0.0
                ))
            
            # Insert amendments
            amendments = protocol_data.get('amendments', [])
            for amendment in amendments:
                self.conn.execute("""
                    INSERT INTO amendments (
                        protocol_id, amendment_number, amendment_date, reason,
                        impact_area, cost_impact, timeline_impact_days, description
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    protocol_id,
                    amendment.get('number'),
                    amendment.get('date'),
                    amendment.get('reason'),
                    amendment.get('impact_area'),
                    amendment.get('cost_impact'),
                    amendment.get('timeline_impact_days'),
                    amendment.get('description')
                ))
            
            # Insert success factors
            success_factors = protocol_data.get('success_factors', [])
            for factor in success_factors:
                self.conn.execute("""
                    INSERT INTO success_factors (
                        protocol_id, factor_category, factor_description, importance_score
                    ) VALUES (?, ?, ?, ?)
                """, (
                    protocol_id,
                    factor.get('category'),
                    factor.get('description'),
                    factor.get('importance_score', 1.0)
                ))
            
            self.conn.commit()
            logger.info(f"Protocol {protocol_id} added to database successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add protocol: {str(e)}")
            self.conn.rollback()
            return False
    
    def get_protocols_by_indication(self, indication: str, min_success_rate: float = 0.0,
                                  max_amendments: int = 10) -> List[Dict[str, Any]]:
        """Get protocols for a specific indication with quality filters"""
        
        try:
            cursor = self.conn.execute("""
                SELECT * FROM protocols 
                WHERE (indication LIKE ? OR indication LIKE ?) 
                AND success_rate >= ? 
                AND amendment_count <= ?
                ORDER BY success_rate DESC, amendment_count ASC
            """, (f"%{indication}%", f"%{indication.lower()}%", min_success_rate, max_amendments))
            
            protocols = []
            for row in cursor.fetchall():
                protocol = dict(row)
                
                # Parse JSON fields
                for field in ['secondary_endpoints', 'inclusion_criteria', 'exclusion_criteria', 
                             'study_design', 'key_learnings', 'raw_data']:
                    if protocol.get(field):
                        try:
                            protocol[field] = json.loads(protocol[field])
                        except json.JSONDecodeError:
                            protocol[field] = protocol[field]  # Keep as string if not valid JSON
                
                # Get associated data
                protocol['endpoints'] = self._get_protocol_endpoints(protocol['protocol_id'])
                protocol['amendments'] = self._get_protocol_amendments(protocol['protocol_id'])
                protocol['success_factors'] = self._get_protocol_success_factors(protocol['protocol_id'])
                
                protocols.append(protocol)
            
            logger.info(f"Retrieved {len(protocols)} protocols for indication: {indication}")
            return protocols
            
        except Exception as e:
            logger.error(f"Failed to retrieve protocols: {str(e)}")
            return []
    
    def get_protocols_by_phase(self, phase: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get protocols by phase"""
        
        try:
            cursor = self.conn.execute("""
                SELECT * FROM protocols 
                WHERE phase = ?
                ORDER BY success_rate DESC, amendment_count ASC
                LIMIT ?
            """, (phase, limit))
            
            protocols = []
            for row in cursor.fetchall():
                protocol = dict(row)
                
                # Parse JSON fields
                for field in ['secondary_endpoints', 'inclusion_criteria', 'exclusion_criteria',
                             'study_design', 'key_learnings', 'raw_data']:
                    if protocol.get(field):
                        try:
                            protocol[field] = json.loads(protocol[field])
                        except json.JSONDecodeError:
                            protocol[field] = protocol[field]
                
                protocols.append(protocol)
            
            return protocols
            
        except Exception as e:
            logger.error(f"Failed to retrieve protocols by phase: {str(e)}")
            return []
    
    def get_successful_protocols(self, min_success_rate: float = 0.8,
                               max_amendments: int = 2) -> List[Dict[str, Any]]:
        """Get most successful protocols across all indications"""
        
        try:
            cursor = self.conn.execute("""
                SELECT * FROM protocols 
                WHERE success_rate >= ? AND amendment_count <= ?
                ORDER BY success_rate DESC, amendment_count ASC, enrollment_rate DESC
                LIMIT 20
            """, (min_success_rate, max_amendments))
            
            protocols = []
            for row in cursor.fetchall():
                protocol = dict(row)
                
                # Parse JSON fields
                for field in ['secondary_endpoints', 'inclusion_criteria', 'exclusion_criteria',
                             'study_design', 'key_learnings', 'raw_data']:
                    if protocol.get(field):
                        try:
                            protocol[field] = json.loads(protocol[field])
                        except json.JSONDecodeError:
                            protocol[field] = protocol[field]
                
                # Get success factors for these high-performing protocols
                protocol['success_factors'] = self._get_protocol_success_factors(protocol['protocol_id'])
                
                protocols.append(protocol)
            
            return protocols
            
        except Exception as e:
            logger.error(f"Failed to retrieve successful protocols: {str(e)}")
            return []
    
    def _get_protocol_endpoints(self, protocol_id: str) -> List[Dict[str, Any]]:
        """Get endpoints for a specific protocol"""
        
        cursor = self.conn.execute("""
            SELECT * FROM endpoints WHERE protocol_id = ?
        """, (protocol_id,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def _get_protocol_amendments(self, protocol_id: str) -> List[Dict[str, Any]]:
        """Get amendments for a specific protocol"""
        
        cursor = self.conn.execute("""
            SELECT * FROM amendments WHERE protocol_id = ? ORDER BY amendment_number
        """, (protocol_id,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def _get_protocol_success_factors(self, protocol_id: str) -> List[Dict[str, Any]]:
        """Get success factors for a specific protocol"""
        
        cursor = self.conn.execute("""
            SELECT * FROM success_factors WHERE protocol_id = ? ORDER BY importance_score DESC
        """, (protocol_id,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_database_statistics(self) -> Dict[str, Any]:
        """Get statistics about the protocol database"""
        
        try:
            stats = {}
            
            # Total protocols
            cursor = self.conn.execute("SELECT COUNT(*) as count FROM protocols")
            stats['total_protocols'] = cursor.fetchone()['count']
            
            # Protocols by phase
            cursor = self.conn.execute("""
                SELECT phase, COUNT(*) as count FROM protocols 
                WHERE phase IS NOT NULL 
                GROUP BY phase
            """)
            stats['by_phase'] = {row['phase']: row['count'] for row in cursor.fetchall()}
            
            # Average success rate
            cursor = self.conn.execute("""
                SELECT AVG(success_rate) as avg_success, AVG(amendment_count) as avg_amendments
                FROM protocols WHERE success_rate IS NOT NULL
            """)
            row = cursor.fetchone()
            stats['average_success_rate'] = row['avg_success'] or 0.0
            stats['average_amendments'] = row['avg_amendments'] or 0.0
            
            # Top indications
            cursor = self.conn.execute("""
                SELECT indication, COUNT(*) as count FROM protocols 
                WHERE indication IS NOT NULL 
                GROUP BY indication ORDER BY count DESC LIMIT 10
            """)
            stats['top_indications'] = [(row['indication'], row['count']) for row in cursor.fetchall()]
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get database statistics: {str(e)}")
            return {}
    
    def search_protocols(self, search_term: str, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search protocols by text and filters"""
        
        try:
            base_query = """
                SELECT * FROM protocols 
                WHERE (title LIKE ? OR indication LIKE ? OR sponsor LIKE ?)
            """
            params = [f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"]
            
            # Add filters
            if filters:
                if 'phase' in filters:
                    base_query += " AND phase = ?"
                    params.append(filters['phase'])
                
                if 'min_success_rate' in filters:
                    base_query += " AND success_rate >= ?"
                    params.append(filters['min_success_rate'])
                
                if 'max_amendments' in filters:
                    base_query += " AND amendment_count <= ?"
                    params.append(filters['max_amendments'])
            
            base_query += " ORDER BY success_rate DESC LIMIT 20"
            
            cursor = self.conn.execute(base_query, params)
            
            protocols = []
            for row in cursor.fetchall():
                protocol = dict(row)
                
                # Parse JSON fields
                for field in ['secondary_endpoints', 'inclusion_criteria', 'exclusion_criteria',
                             'study_design', 'key_learnings', 'raw_data']:
                    if protocol.get(field):
                        try:
                            protocol[field] = json.loads(protocol[field])
                        except json.JSONDecodeError:
                            protocol[field] = protocol[field]
                
                protocols.append(protocol)
            
            return protocols
            
        except Exception as e:
            logger.error(f"Protocol search failed: {str(e)}")
            return []
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def __del__(self):
        """Cleanup on deletion"""
        self.close()