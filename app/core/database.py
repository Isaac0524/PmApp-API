from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from .config import Config
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database connection manager for Laravel integration"""
    
    def __init__(self):
        self.config = Config()
        self.engine = None
        self.SessionLocal = None
        self._setup_database()
    
    def _setup_database(self):
        """Setup database connection"""
        try:
            self.engine = create_engine(
                self.config.DATABASE_URL,
                poolclass=StaticPool,
                pool_recycle=3600,
                echo=False
            )
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            logger.info("Database connection established successfully")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    def get_session(self):
        """Get database session"""
        return self.SessionLocal()
    
    def test_connection(self):
        """Test database connection"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                return result.fetchone() is not None
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def get_project_by_id(self, project_id):
        """Get project details by ID"""
        session = self.get_session()
        try:
            query = text("""
                SELECT p.id, p.title, p.description, p.owner_id, p.status, p.due_date,
                       u.name as owner_name, u.email as owner_email
                FROM projects p
                JOIN users u ON p.owner_id = u.id
                WHERE p.id = :project_id
            """)
            result = session.execute(query, {"project_id": project_id})
            return dict(result.fetchone()._mapping) if result else None
        finally:
            session.close()
    
    def get_all_projects(self):
        """Get all projects for memory/context"""
        session = self.get_session()
        try:
            query = text("""
                SELECT p.id, p.title, p.description, p.status, p.due_date,
                       u.name as owner_name
                FROM projects p
                JOIN users u ON p.owner_id = u.id
                ORDER BY p.created_at DESC
            """)
            result = session.execute(query)
            return [dict(row._mapping) for row in result]
        finally:
            session.close()
    
    def get_activities_by_project(self, project_id):
        """Get activities for a project"""
        session = self.get_session()
        try:
            query = text("""
                SELECT id, title, description, status, due_date
                FROM activities
                WHERE project_id = :project_id
                ORDER BY created_at ASC
            """)
            result = session.execute(query, {"project_id": project_id})
            return [dict(row._mapping) for row in result]
        finally:
            session.close()
    
    def get_tasks_by_activity(self, activity_id):
        """Get tasks for an activity"""
        session = self.get_session()
        try:
            query = text("""
                SELECT id, title, description, status, priority, due_date
                FROM tasks
                WHERE activity_id = :activity_id
                ORDER BY created_at ASC
            """)
            result = session.execute(query, {"activity_id": activity_id})
            return [dict(row._mapping) for row in result]
        finally:
            session.close()
    
    def create_activity(self, project_id, title, description, status='pending', due_date=None):
        """Create a new activity"""
        session = self.get_session()
        try:
            query = text("""
                INSERT INTO activities (project_id, title, description, status, due_date, created_at, updated_at)
                VALUES (:project_id, :title, :description, :status, :due_date, NOW(), NOW())
            """)
            session.execute(query, {
                "project_id": project_id,
                "title": title,
                "description": description,
                "status": status,
                "due_date": due_date
            })
            session.commit()
            
            # Get the inserted ID
            result = session.execute(text("SELECT LAST_INSERT_ID() as id"))
            return result.fetchone().id
        finally:
            session.close()
    
    def create_task(self, activity_id, title, description, priority='medium', status='pending', due_date=None):
        """Create a new task"""
        session = self.get_session()
        try:
            query = text("""
                INSERT INTO tasks (activity_id, title, description, priority, status, due_date, created_at, updated_at)
                VALUES (:activity_id, :title, :description, :priority, :status, :due_date, NOW(), NOW())
            """)
            session.execute(query, {
                "activity_id": activity_id,
                "title": title,
                "description": description,
                "priority": priority,
                "status": status,
                "due_date": due_date
            })
            session.commit()
            
            # Get the inserted ID
            result = session.execute(text("SELECT LAST_INSERT_ID() as id"))
            return result.fetchone().id
        finally:
            session.close()

# Global database manager instance
db_manager = DatabaseManager()
