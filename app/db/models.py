from sqlalchemy import Column, String, Integer, Float, Date, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app_analytics.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class AppMetrics(Base):
    """
    Model representing app metrics data.
    """
    __tablename__ = "app_metrics"

    id = Column(Integer, primary_key=True, index=True)
    app_name = Column(String, index=True, nullable=False)
    platform = Column(String, index=True, nullable=False)
    date = Column(Date, index=True, nullable=False)
    country = Column(String, index=True, nullable=False)
    installs = Column(Integer, nullable=False)
    in_app_revenue = Column(Float, nullable=False)
    ads_revenue = Column(Float, nullable=False)
    ua_cost = Column(Float, nullable=False)

    def __repr__(self):
        return f"<AppMetrics(app_name='{self.app_name}', platform='{self.platform}', date='{self.date}', country='{self.country}')>"


def get_db():
    """
    Get database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database tables.
    """
    Base.metadata.create_all(bind=engine)