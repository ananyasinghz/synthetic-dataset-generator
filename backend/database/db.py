from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite database file (stored locally)
DATABASE_URL = "sqlite:///synthetic_datasets.db"

# Create engine & session
engine = create_engine(DATABASE_URL, echo=True, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class
Base = declarative_base()

# Dataset model
class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)   # Limit length, safer
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=False)

# Initialize database
def init_db():
    Base.metadata.create_all(bind=engine)

# Save dataset entry
def save_dataset(name: str, description: str, content: str) -> Dataset:
    session = SessionLocal()
    try:
        dataset = Dataset(name=name, description=description, content=content)
        session.add(dataset)
        session.commit()
        session.refresh(dataset)
        return dataset
    finally:
        session.close()

# Get all datasets
def get_datasets():
    session = SessionLocal()
    try:
        return session.query(Dataset).all()
    finally:
        session.close()
