from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    pull_request_id = Column(Integer, nullable=True)
    message = Column(String)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrComments(Base):
    __tablename__ = "pr_comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pull_request_id = Column(Integer)
    author_user_id = Column(Integer)
    body = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrCommits(Base):
    __tablename__ = "pr_commits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pull_request_id = Column(Integer)
    commit_hash = Column(String)
    message = Column(String, nullable=True)
    committed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrStatusHistory(Base):
    __tablename__ = "pr_status_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pull_request_id = Column(Integer)
    changed_by_user_id = Column(Integer)
    from_status = Column(String, nullable=True)
    to_status = Column(String)
    changed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PullRequests(Base):
    __tablename__ = "pull_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    repository_id = Column(Integer)
    author_user_id = Column(Integer)
    title = Column(String)
    description = Column(String, nullable=True)
    status = Column(String)
    source_branch = Column(String)
    target_branch = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    merged_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    closed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Repositories(Base):
    __tablename__ = "repositories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_user_id = Column(Integer)
    name = Column(String)
    description = Column(String, nullable=True)
    url = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RepositoryMembers(Base):
    __tablename__ = "repository_members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    repository_id = Column(Integer)
    user_id = Column(Integer)
    granted_by_user_id = Column(Integer)
    granted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pull_request_id = Column(Integer)
    reviewer_user_id = Column(Integer)
    status = Column(String)
    comment = Column(String, nullable=True)
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserInvitations(Base):
    __tablename__ = "user_invitations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invited_by_user_id = Column(Integer)
    email = Column(String)
    role = Column(String)
    token = Column(String)
    accepted = Column(Integer)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


