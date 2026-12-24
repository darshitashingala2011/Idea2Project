from sqlalchemy import Column, Integer,String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from backend.database import Base

class IdeaModel(Base):
    __tablename__ = "ideas"

    id = Column(Integer,primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)

class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ProjectModel(Base):
    __tablename__ = "projects"

    id= Column(Integer, primary_key = True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(50), default="Planning")

    user_id = Column(Integer,ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AnalysisModel(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)

    idea = Column(Text, nullable=False)
    analysis = Column(Text, nullable=False)

    user_id= Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# Chat History Model
class ChatMessageModel(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)

    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )



class SRSModel(Base):
    __tablename__ = "srs_documents"

    id = Column(Integer, primary_key=True, index=True)
    idea = Column(Text, nullable=False)
    srs_content = Column(Text, nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class TechStackModel(Base):
    __tablename__ = "tech_stacks"

    id = Column(Integer, primary_key=True, index=True)
    idea = Column(Text, nullable=False)
    recommendations = Column(Text, nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )



class RoadmapModel(Base):
    __tablename__ = "roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    idea = Column(Text, nullable=False)
    roadmap = Column(Text, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )




class ArchitectureModel(Base):
    __tablename__ = "architectures"

    id = Column(Integer, primary_key=True, index=True)
    idea = Column(Text, nullable=False)
    architecture = Column(Text, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())




class DatabaseSchemaModel(Base):
    __tablename__ = "database_schemas"

    id = Column(Integer, primary_key=True, index=True)
    idea = Column(Text, nullable=False)
    schema_content = Column(Text, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())




class APIDesignModel(Base):
    __tablename__ = "api_designs"

    id = Column(Integer, primary_key=True, index=True)
    idea = Column(Text, nullable=False)
    api_design = Column(Text, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class GitHubAccountModel(Base):
    __tablename__ = "github_accounts"

    id = Column(Integer, primary_key=True, index=True)

    github_user_id = Column(String(100), unique=True, nullable=False)
    username = Column(String(100), nullable=False)

    access_token = Column(Text, nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class CodeReviewModel(Base):
    __tablename__ = "code_reviews"

    id = Column(Integer, primary_key=True, index=True)

    repository_name = Column(String(255), nullable=False)

    total_files = Column(Integer, nullable=False)
    total_batches = Column(Integer, nullable=False)
    successful_batches = Column(Integer, nullable=False)

    report = Column(Text, nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )