"""Analytics service for learning progress tracking."""

from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from app.database import Flashcard, ReviewSession, User
from app.models import LearningAnalytics


class AnalyticsService:
    """Service for learning analytics."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_learning_analytics(self, user_id: int) -> LearningAnalytics:
        """Get comprehensive learning analytics for a user."""
        # Get basic card statistics
        total_cards = self.db.query(Flashcard).filter(Flashcard.user_id == user_id).count()
        mastered_cards = self.db.query(Flashcard).filter(
            and_(Flashcard.user_id == user_id, Flashcard.status == "mastered")
        ).count()
        learning_cards = self.db.query(Flashcard).filter(
            and_(Flashcard.user_id == user_id, Flashcard.status == "learning")
        ).count()
        review_cards = self.db.query(Flashcard).filter(
            and_(Flashcard.user_id == user_id, Flashcard.status == "review")
        ).count()
        
        # Calculate average accuracy from recent reviews
        recent_reviews = self.db.query(ReviewSession).filter(
            ReviewSession.user_id == user_id
        ).order_by(desc(ReviewSession.created_at)).limit(10).all()
        
        if recent_reviews:
            average_accuracy = sum(r.response_accuracy for r in recent_reviews) / len(recent_reviews)
        else:
            average_accuracy = 0.0
        
        # Calculate study streak
        study_streak = self._calculate_study_streak(user_id)
        
        # Get last study date
        last_review = self.db.query(ReviewSession).filter(
            ReviewSession.user_id == user_id
        ).order_by(desc(ReviewSession.created_at)).first()
        
        last_study_date = last_review.created_at if last_review else None
        
        # Generate performance trend (simplified)
        performance_trend = self._generate_performance_trend(user_id)
        
        return LearningAnalytics(
            user_id=user_id,
            total_cards=total_cards,
            mastered_cards=mastered_cards,
            learning_cards=learning_cards,
            review_cards=review_cards,
            average_accuracy=average_accuracy,
            study_streak=study_streak,
            last_study_date=last_study_date,
            performance_trend=performance_trend
        )
    
    def _calculate_study_streak(self, user_id: int) -> int:
        """Calculate consecutive study days."""
        # Get all unique study dates
        study_dates = self.db.query(
            func.date(ReviewSession.created_at).label('study_date')
        ).filter(
            ReviewSession.user_id == user_id
        ).distinct().order_by(desc('study_date')).all()
        
        if not study_dates:
            return 0
        
        # Calculate streak
        streak = 0
        current_date = datetime.now().date()
        
        for study_date in study_dates:
            if study_date.study_date == current_date:
                streak += 1
                current_date -= timedelta(days=1)
            else:
                break
        
        return streak
    
    def _generate_performance_trend(self, user_id: int) -> List[float]:
        """Generate performance trend data."""
        # Get reviews from the last 7 days
        week_ago = datetime.now() - timedelta(days=7)
        
        reviews = self.db.query(ReviewSession).filter(
            and_(
                ReviewSession.user_id == user_id,
                ReviewSession.created_at >= week_ago
            )
        ).order_by(ReviewSession.created_at).all()
        
        # Group by day and calculate average accuracy
        daily_performance = {}
        for review in reviews:
            day = review.created_at.date()
            if day not in daily_performance:
                daily_performance[day] = []
            daily_performance[day].append(review.response_accuracy)
        
        # Calculate daily averages
        trend = []
        for i in range(7):
            date = (datetime.now() - timedelta(days=6-i)).date()
            if date in daily_performance:
                avg_accuracy = sum(daily_performance[date]) / len(daily_performance[date])
                trend.append(avg_accuracy)
            else:
                trend.append(0.0)
        
        return trend
    
    def get_detailed_analytics(self, user_id: int) -> Dict[str, Any]:
        """Get detailed analytics with charts data."""
        analytics = self.get_learning_analytics(user_id)
        
        # Card difficulty distribution
        difficulty_dist = self.db.query(
            Flashcard.difficulty,
            func.count(Flashcard.id).label('count')
        ).filter(
            Flashcard.user_id == user_id
        ).group_by(Flashcard.difficulty).all()
        
        difficulty_data = [
            {"name": dist.difficulty.title(), "value": dist.count}
            for dist in difficulty_dist
        ]
        
        # Recent performance by difficulty
        recent_reviews = self.db.query(ReviewSession).join(Flashcard).filter(
            ReviewSession.user_id == user_id
        ).order_by(desc(ReviewSession.created_at)).limit(20).all()
        
        performance_by_difficulty = {}
        for review in recent_reviews:
            difficulty = review.flashcard.difficulty
            if difficulty not in performance_by_difficulty:
                performance_by_difficulty[difficulty] = []
            performance_by_difficulty[difficulty].append(review.response_accuracy)
        
        difficulty_performance = {
            difficulty: sum(scores) / len(scores) if scores else 0
            for difficulty, scores in performance_by_difficulty.items()
        }
        
        return {
            "basic_analytics": analytics,
            "difficulty_distribution": difficulty_data,
            "performance_by_difficulty": difficulty_performance,
            "recent_activity": self._get_recent_activity(user_id),
        }
    
    def _get_recent_activity(self, user_id: int) -> List[Dict[str, Any]]:
        """Get recent study activity."""
        recent_reviews = self.db.query(ReviewSession).filter(
            ReviewSession.user_id == user_id
        ).order_by(desc(ReviewSession.created_at)).limit(10).all()
        
        activity = []
        for review in recent_reviews:
            activity.append({
                "date": review.created_at.isoformat(),
                "accuracy": review.response_accuracy,
                "response_time": review.response_time,
                "flashcard_id": review.flashcard_id,
            })
        
        return activity
