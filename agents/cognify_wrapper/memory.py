"""Memory Management for Cognify Agent - Short-term and Long-term Memory."""

import json
import logging
import aiosqlite
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import deque
from dataclasses import dataclass, asdict
import hashlib

_logger = logging.getLogger(__name__)


@dataclass
class Interaction:
    """Represents a single interaction in memory."""
    user_id: str
    flashcard_id: str
    timestamp: datetime
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    performance_metrics: Dict[str, Any]
    context: Optional[Dict[str, Any]] = None


class ShortTermMemory:
    """Short-term memory for recent interactions and conversation context."""
    
    def __init__(self, max_size: int = 50):
        """Initialize short-term memory.
        
        Args:
            max_size: Maximum number of interactions to keep in memory
        """
        self.max_size = max_size
        self._memory: Dict[str, deque] = {}  # user_id -> deque of interactions
        self._conversation_context: Dict[str, List[Dict[str, Any]]] = {}  # user_id -> conversation history
    
    def add_interaction(self, interaction: Interaction):
        """Add an interaction to short-term memory."""
        user_id = interaction.user_id
        
        if user_id not in self._memory:
            self._memory[user_id] = deque(maxlen=self.max_size)
        
        self._memory[user_id].append(interaction)
        _logger.debug(f"Added interaction to STM for user {user_id}")
    
    def get_recent_interactions(self, user_id: str, limit: int = 10) -> List[Interaction]:
        """Get recent interactions for a user."""
        if user_id not in self._memory:
            return []
        
        interactions = list(self._memory[user_id])
        return interactions[-limit:] if limit else interactions
    
    def get_user_patterns(self, user_id: str) -> Dict[str, Any]:
        """Analyze patterns from recent interactions."""
        interactions = self.get_recent_interactions(user_id, limit=20)
        
        if not interactions:
            return {}
        
        # Calculate patterns
        total_interactions = len(interactions)
        avg_accuracy = sum(i.performance_metrics.get("response_accuracy", 0) for i in interactions) / total_interactions
        avg_time = sum(i.performance_metrics.get("response_time", 0) for i in interactions) / total_interactions
        
        # Difficulty trends
        difficulties = [i.output_data.get("difficulty_score", 0.5) for i in interactions]
        difficulty_trend = "increasing" if len(difficulties) > 1 and difficulties[-1] > difficulties[0] else "stable"
        
        # Performance trends
        recent_accuracy = sum(i.performance_metrics.get("response_accuracy", 0) for i in interactions[-5:]) / min(5, total_interactions)
        earlier_accuracy = sum(i.performance_metrics.get("response_accuracy", 0) for i in interactions[:-5]) / max(1, total_interactions - 5) if total_interactions > 5 else recent_accuracy
        performance_trend = "improving" if recent_accuracy > earlier_accuracy else "declining" if recent_accuracy < earlier_accuracy else "stable"
        
        return {
            "total_interactions": total_interactions,
            "avg_accuracy": avg_accuracy,
            "avg_response_time": avg_time,
            "difficulty_trend": difficulty_trend,
            "performance_trend": performance_trend,
            "recent_accuracy": recent_accuracy,
            "current_difficulty_range": (min(difficulties), max(difficulties)) if difficulties else (0.5, 0.5)
        }
    
    def add_conversation_context(self, user_id: str, role: str, content: str):
        """Add to conversation context for LLM."""
        if user_id not in self._conversation_context:
            self._conversation_context[user_id] = []
        
        self._conversation_context[user_id].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only recent conversation (last 20 messages)
        if len(self._conversation_context[user_id]) > 20:
            self._conversation_context[user_id] = self._conversation_context[user_id][-20:]
    
    def get_conversation_context(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get conversation context for LLM."""
        if user_id not in self._conversation_context:
            return []
        return self._conversation_context[user_id][-limit:]
    
    def clear_user_memory(self, user_id: str):
        """Clear all memory for a user."""
        if user_id in self._memory:
            del self._memory[user_id]
        if user_id in self._conversation_context:
            del self._conversation_context[user_id]


class LongTermMemory:
    """Long-term memory for persistent storage of learning patterns and user data."""
    
    def __init__(self, db_path: str):
        """Initialize long-term memory.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._initialized = False
    
    async def initialize(self):
        """Initialize the database schema."""
        if self._initialized:
            return
        
        async with aiosqlite.connect(self.db_path) as db:
            # User learning profiles
            await db.execute("""
                CREATE TABLE IF NOT EXISTS user_profiles (
                    user_id TEXT PRIMARY KEY,
                    learning_style TEXT,
                    preferred_difficulty_range TEXT,
                    performance_history TEXT,
                    preferences TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Flashcard learning history
            await db.execute("""
                CREATE TABLE IF NOT EXISTS flashcard_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    flashcard_id TEXT NOT NULL,
                    review_count INTEGER DEFAULT 0,
                    correct_count INTEGER DEFAULT 0,
                    avg_accuracy REAL,
                    avg_response_time REAL,
                    difficulty_progression TEXT,
                    last_reviewed TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, flashcard_id)
                )
            """)
            
            # Learning patterns and insights
            await db.execute("""
                CREATE TABLE IF NOT EXISTS learning_patterns (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    pattern_type TEXT NOT NULL,
                    pattern_data TEXT NOT NULL,
                    confidence REAL,
                    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_used TIMESTAMP
                )
            """)
            
            # Semantic memory cache (for LLM responses)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS semantic_cache (
                    query_hash TEXT PRIMARY KEY,
                    query_text TEXT NOT NULL,
                    response_text TEXT NOT NULL,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    access_count INTEGER DEFAULT 1
                )
            """)
            
            await db.commit()
        
        self._initialized = True
        _logger.info(f"Initialized LTM database at {self.db_path}")
    
    async def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user learning profile."""
        await self.initialize()
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM user_profiles WHERE user_id = ?",
                (user_id,)
            )
            row = await cursor.fetchone()
            
            if row:
                return {
                    "user_id": row["user_id"],
                    "learning_style": json.loads(row["learning_style"]) if row["learning_style"] else None,
                    "preferred_difficulty_range": json.loads(row["preferred_difficulty_range"]) if row["preferred_difficulty_range"] else None,
                    "performance_history": json.loads(row["performance_history"]) if row["performance_history"] else None,
                    "preferences": json.loads(row["preferences"]) if row["preferences"] else None,
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
        return None
    
    async def update_user_profile(self, user_id: str, profile_data: Dict[str, Any]):
        """Update or create user learning profile."""
        await self.initialize()
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO user_profiles 
                (user_id, learning_style, preferred_difficulty_range, performance_history, preferences, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                json.dumps(profile_data.get("learning_style")),
                json.dumps(profile_data.get("preferred_difficulty_range")),
                json.dumps(profile_data.get("performance_history")),
                json.dumps(profile_data.get("preferences")),
                datetime.now().isoformat()
            ))
            await db.commit()
    
    async def get_flashcard_history(self, user_id: str, flashcard_id: str) -> Optional[Dict[str, Any]]:
        """Get learning history for a specific flashcard."""
        await self.initialize()
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM flashcard_history WHERE user_id = ? AND flashcard_id = ?",
                (user_id, flashcard_id)
            )
            row = await cursor.fetchone()
            
            if row:
                return {
                    "user_id": row["user_id"],
                    "flashcard_id": row["flashcard_id"],
                    "review_count": row["review_count"],
                    "correct_count": row["correct_count"],
                    "avg_accuracy": row["avg_accuracy"],
                    "avg_response_time": row["avg_response_time"],
                    "difficulty_progression": json.loads(row["difficulty_progression"]) if row["difficulty_progression"] else [],
                    "last_reviewed": row["last_reviewed"]
                }
        return None
    
    async def update_flashcard_history(
        self, 
        user_id: str, 
        flashcard_id: str, 
        accuracy: float, 
        response_time: float, 
        difficulty_score: float
    ):
        """Update flashcard learning history."""
        await self.initialize()
        
        history = await self.get_flashcard_history(user_id, flashcard_id)
        
        if history:
            # Update existing
            new_review_count = history["review_count"] + 1
            new_correct_count = history["correct_count"] + (1 if accuracy >= 0.7 else 0)
            new_avg_accuracy = ((history["avg_accuracy"] * history["review_count"]) + accuracy) / new_review_count
            new_avg_time = ((history["avg_response_time"] * history["review_count"]) + response_time) / new_review_count
            
            progression = history["difficulty_progression"]
            progression.append({"score": difficulty_score, "timestamp": datetime.now().isoformat()})
            
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    UPDATE flashcard_history 
                    SET review_count = ?, correct_count = ?, avg_accuracy = ?, 
                        avg_response_time = ?, difficulty_progression = ?, last_reviewed = ?
                    WHERE user_id = ? AND flashcard_id = ?
                """, (
                    new_review_count,
                    new_correct_count,
                    new_avg_accuracy,
                    new_avg_time,
                    json.dumps(progression),
                    datetime.now().isoformat(),
                    user_id,
                    flashcard_id
                ))
                await db.commit()
        else:
            # Create new
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT INTO flashcard_history 
                    (user_id, flashcard_id, review_count, correct_count, avg_accuracy, 
                     avg_response_time, difficulty_progression, last_reviewed)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_id,
                    flashcard_id,
                    1,
                    1 if accuracy >= 0.7 else 0,
                    accuracy,
                    response_time,
                    json.dumps([{"score": difficulty_score, "timestamp": datetime.now().isoformat()}]),
                    datetime.now().isoformat()
                ))
                await db.commit()
    
    async def save_learning_pattern(self, user_id: str, pattern_type: str, pattern_data: Dict[str, Any], confidence: float = 1.0):
        """Save a discovered learning pattern."""
        await self.initialize()
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO learning_patterns (user_id, pattern_type, pattern_data, confidence, last_used)
                VALUES (?, ?, ?, ?, ?)
            """, (
                user_id,
                pattern_type,
                json.dumps(pattern_data),
                confidence,
                datetime.now().isoformat()
            ))
            await db.commit()
    
    async def get_learning_patterns(self, user_id: str, pattern_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get learning patterns for a user."""
        await self.initialize()
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            if pattern_type:
                cursor = await db.execute(
                    "SELECT * FROM learning_patterns WHERE user_id = ? AND pattern_type = ? ORDER BY discovered_at DESC",
                    (user_id, pattern_type)
                )
            else:
                cursor = await db.execute(
                    "SELECT * FROM learning_patterns WHERE user_id = ? ORDER BY discovered_at DESC",
                    (user_id,)
                )
            
            rows = await cursor.fetchall()
            return [
                {
                    "id": row["id"],
                    "pattern_type": row["pattern_type"],
                    "pattern_data": json.loads(row["pattern_data"]),
                    "confidence": row["confidence"],
                    "discovered_at": row["discovered_at"],
                    "last_used": row["last_used"]
                }
                for row in rows
            ]
    
    async def semantic_cache_lookup(self, query: str) -> Optional[str]:
        """Look up cached LLM response."""
        await self.initialize()
        
        query_hash = hashlib.sha256(query.encode()).hexdigest()
        
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT response_text FROM semantic_cache WHERE query_hash = ?",
                (query_hash,)
            )
            row = await cursor.fetchone()
            
            if row:
                # Update access stats
                await db.execute("""
                    UPDATE semantic_cache 
                    SET last_accessed = ?, access_count = access_count + 1
                    WHERE query_hash = ?
                """, (datetime.now().isoformat(), query_hash))
                await db.commit()
                return row[0]
        
        return None
    
    async def semantic_cache_save(self, query: str, response: str, metadata: Optional[Dict[str, Any]] = None):
        """Save LLM response to semantic cache."""
        await self.initialize()
        
        query_hash = hashlib.sha256(query.encode()).hexdigest()
        
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO semantic_cache 
                (query_hash, query_text, response_text, metadata, last_accessed)
                VALUES (?, ?, ?, ?, ?)
            """, (
                query_hash,
                query,
                response,
                json.dumps(metadata) if metadata else None,
                datetime.now().isoformat()
            ))
            await db.commit()
