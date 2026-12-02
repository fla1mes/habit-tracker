from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database.session import Base



class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)
<<<<<<< HEAD

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username{self.username!r})>"
=======
    habits = relationship("Habit", back_populates="owner", cascade="all, delete-orphan")
    def __repr__(self) -> str:
        return f"<User(id={self.id}, username{self.username!r})>"

class Habit(Base):
    __tablename__ = "habits"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)            
    user_id = Column(Integer, ForeignKey("users.id"))  
    is_archived = Column(Boolean, default=False) 
    frequency_days = Column(Integer, default=1) #Периодичность привычки
    created_at = Column(DateTime, default=func.now(), nullable=False)
    owner = relationship("User", back_populates="habits") #Вернет объект User
    def __repr__(self):
        return f"<Habit(id={self.id}, title='{self.title}')>"
>>>>>>> feature/database-setup
