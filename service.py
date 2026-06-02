from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_pr_status_history(
    request: Request,
    db: Session,
):

    query = db.query(models.PrStatusHistory)

    pr_status_history_all = query.all()
    pr_status_history_all = (
        [new_data.to_dict() for new_data in pr_status_history_all]
        if pr_status_history_all
        else pr_status_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_status_history_all": pr_status_history_all},
    }
    return res


async def get_pr_status_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrStatusHistory)
    query = query.filter(and_(models.PrStatusHistory.id == id))

    pr_status_history_one = query.first()

    pr_status_history_one = (
        (
            pr_status_history_one.to_dict()
            if hasattr(pr_status_history_one, "to_dict")
            else vars(pr_status_history_one)
        )
        if pr_status_history_one
        else pr_status_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_status_history_one": pr_status_history_one},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "pull_request_id": pull_request_id,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "pull_request_id": pull_request_id,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def get_user_invitations(
    request: Request,
    db: Session,
):

    query = db.query(models.UserInvitations)

    user_invitations_all = query.all()
    user_invitations_all = (
        [new_data.to_dict() for new_data in user_invitations_all]
        if user_invitations_all
        else user_invitations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_invitations_all": user_invitations_all},
    }
    return res


async def get_user_invitations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserInvitations)
    query = query.filter(and_(models.UserInvitations.id == id))

    user_invitations_one = query.first()

    user_invitations_one = (
        (
            user_invitations_one.to_dict()
            if hasattr(user_invitations_one, "to_dict")
            else vars(user_invitations_one)
        )
        if user_invitations_one
        else user_invitations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_invitations_one": user_invitations_one},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    reviewer_user_id: Union[int, float] = raw_data.reviewer_user_id
    status: str = raw_data.status
    comment: str = raw_data.comment
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    record_to_be_added = {
        "status": status,
        "comment": comment,
        "reviewed_at_dt": reviewed_at_dt,
        "pull_request_id": pull_request_id,
        "reviewer_user_id": reviewer_user_id,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    reviewer_user_id: Union[int, float] = raw_data.reviewer_user_id
    status: str = raw_data.status
    comment: str = raw_data.comment
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "comment": comment,
            "reviewed_at_dt": reviewed_at_dt,
            "pull_request_id": pull_request_id,
            "reviewer_user_id": reviewer_user_id,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def get_pr_commits(
    request: Request,
    db: Session,
):

    query = db.query(models.PrCommits)

    pr_commits_all = query.all()
    pr_commits_all = (
        [new_data.to_dict() for new_data in pr_commits_all]
        if pr_commits_all
        else pr_commits_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_commits_all": pr_commits_all},
    }
    return res


async def get_pr_commits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrCommits)
    query = query.filter(and_(models.PrCommits.id == id))

    pr_commits_one = query.first()

    pr_commits_one = (
        (
            pr_commits_one.to_dict()
            if hasattr(pr_commits_one, "to_dict")
            else vars(pr_commits_one)
        )
        if pr_commits_one
        else pr_commits_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_commits_one": pr_commits_one},
    }
    return res


async def post_pr_commits(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrCommits,
):
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    commit_hash: str = raw_data.commit_hash
    message: str = raw_data.message
    committed_at_dt: str = convert_to_datetime(raw_data.committed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "message": message,
        "commit_hash": commit_hash,
        "created_at_dt": created_at_dt,
        "committed_at_dt": committed_at_dt,
        "pull_request_id": pull_request_id,
    }
    new_pr_commits = models.PrCommits(**record_to_be_added)
    db.add(new_pr_commits)
    db.commit()
    db.refresh(new_pr_commits)
    pr_commits_inserted_record = new_pr_commits.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_commits_inserted_record": pr_commits_inserted_record},
    }
    return res


async def put_pr_commits_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrCommitsId,
):
    id: str = raw_data.id
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    commit_hash: str = raw_data.commit_hash
    message: str = raw_data.message
    committed_at_dt: str = convert_to_datetime(raw_data.committed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PrCommits)
    query = query.filter(and_(models.PrCommits.id == id))
    pr_commits_edited_record = query.first()

    if pr_commits_edited_record:
        for key, value in {
            "id": id,
            "message": message,
            "commit_hash": commit_hash,
            "created_at_dt": created_at_dt,
            "committed_at_dt": committed_at_dt,
            "pull_request_id": pull_request_id,
        }.items():
            setattr(pr_commits_edited_record, key, value)

        db.commit()

        db.refresh(pr_commits_edited_record)

        pr_commits_edited_record = (
            pr_commits_edited_record.to_dict()
            if hasattr(pr_commits_edited_record, "to_dict")
            else vars(pr_commits_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_commits_edited_record": pr_commits_edited_record},
    }
    return res


async def get_repositories(
    request: Request,
    db: Session,
):

    query = db.query(models.Repositories)

    repositories_all = query.all()
    repositories_all = (
        [new_data.to_dict() for new_data in repositories_all]
        if repositories_all
        else repositories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"repositories_all": repositories_all},
    }
    return res


async def get_repositories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Repositories)
    query = query.filter(and_(models.Repositories.id == id))

    repositories_one = query.first()

    repositories_one = (
        (
            repositories_one.to_dict()
            if hasattr(repositories_one, "to_dict")
            else vars(repositories_one)
        )
        if repositories_one
        else repositories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"repositories_one": repositories_one},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """wN7OCrZEFBhZIKwE3ZnBOKJU2jqdK3v2nkZBthMLJYI=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_repository_members(
    request: Request,
    db: Session,
):

    query = db.query(models.RepositoryMembers)

    repository_members_all = query.all()
    repository_members_all = (
        [new_data.to_dict() for new_data in repository_members_all]
        if repository_members_all
        else repository_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"repository_members_all": repository_members_all},
    }
    return res


async def get_repository_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RepositoryMembers)
    query = query.filter(and_(models.RepositoryMembers.id == id))

    repository_members_one = query.first()

    repository_members_one = (
        (
            repository_members_one.to_dict()
            if hasattr(repository_members_one, "to_dict")
            else vars(repository_members_one)
        )
        if repository_members_one
        else repository_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"repository_members_one": repository_members_one},
    }
    return res


async def post_repository_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostRepositoryMembers,
):
    repository_id: Union[int, float] = raw_data.repository_id
    user_id: Union[int, float] = raw_data.user_id
    granted_by_user_id: Union[int, float] = raw_data.granted_by_user_id
    granted_at_dt: str = convert_to_datetime(raw_data.granted_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "granted_at_dt": granted_at_dt,
        "repository_id": repository_id,
        "granted_by_user_id": granted_by_user_id,
    }
    new_repository_members = models.RepositoryMembers(**record_to_be_added)
    db.add(new_repository_members)
    db.commit()
    db.refresh(new_repository_members)
    repository_members_inserted_record = new_repository_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "repository_members_inserted_record": repository_members_inserted_record
        },
    }
    return res


async def put_repository_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRepositoryMembersId,
):
    id: str = raw_data.id
    repository_id: Union[int, float] = raw_data.repository_id
    user_id: Union[int, float] = raw_data.user_id
    granted_by_user_id: Union[int, float] = raw_data.granted_by_user_id
    granted_at_dt: str = convert_to_datetime(raw_data.granted_at_dt)

    query = db.query(models.RepositoryMembers)
    query = query.filter(and_(models.RepositoryMembers.id == id))
    repository_members_edited_record = query.first()

    if repository_members_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "granted_at_dt": granted_at_dt,
            "repository_id": repository_id,
            "granted_by_user_id": granted_by_user_id,
        }.items():
            setattr(repository_members_edited_record, key, value)

        db.commit()

        db.refresh(repository_members_edited_record)

        repository_members_edited_record = (
            repository_members_edited_record.to_dict()
            if hasattr(repository_members_edited_record, "to_dict")
            else vars(repository_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"repository_members_edited_record": repository_members_edited_record},
    }
    return res


async def delete_repository_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RepositoryMembers)
    query = query.filter(and_(models.RepositoryMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        repository_members_deleted = record_to_delete.to_dict()
    else:
        repository_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"repository_members_deleted": repository_members_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_pr_comments(
    request: Request,
    db: Session,
):

    query = db.query(models.PrComments)

    pr_comments_all = query.all()
    pr_comments_all = (
        [new_data.to_dict() for new_data in pr_comments_all]
        if pr_comments_all
        else pr_comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_comments_all": pr_comments_all},
    }
    return res


async def get_pr_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrComments)
    query = query.filter(and_(models.PrComments.id == id))

    pr_comments_one = query.first()

    pr_comments_one = (
        (
            pr_comments_one.to_dict()
            if hasattr(pr_comments_one, "to_dict")
            else vars(pr_comments_one)
        )
        if pr_comments_one
        else pr_comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_comments_one": pr_comments_one},
    }
    return res


async def post_pr_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrComments,
):
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    body: str = raw_data.body
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "author_user_id": author_user_id,
        "pull_request_id": pull_request_id,
    }
    new_pr_comments = models.PrComments(**record_to_be_added)
    db.add(new_pr_comments)
    db.commit()
    db.refresh(new_pr_comments)
    pr_comments_inserted_record = new_pr_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_comments_inserted_record": pr_comments_inserted_record},
    }
    return res


async def put_pr_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrCommentsId,
):
    id: str = raw_data.id
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    body: str = raw_data.body
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PrComments)
    query = query.filter(and_(models.PrComments.id == id))
    pr_comments_edited_record = query.first()

    if pr_comments_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "author_user_id": author_user_id,
            "pull_request_id": pull_request_id,
        }.items():
            setattr(pr_comments_edited_record, key, value)

        db.commit()

        db.refresh(pr_comments_edited_record)

        pr_comments_edited_record = (
            pr_comments_edited_record.to_dict()
            if hasattr(pr_comments_edited_record, "to_dict")
            else vars(pr_comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_comments_edited_record": pr_comments_edited_record},
    }
    return res


async def delete_pr_comments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrComments)
    query = query.filter(and_(models.PrComments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pr_comments_deleted = record_to_delete.to_dict()
    else:
        pr_comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_comments_deleted": pr_comments_deleted},
    }
    return res


async def delete_pr_commits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrCommits)
    query = query.filter(and_(models.PrCommits.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pr_commits_deleted = record_to_delete.to_dict()
    else:
        pr_commits_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_commits_deleted": pr_commits_deleted},
    }
    return res


async def post_repositories(
    request: Request,
    db: Session,
    raw_data: schemas.PostRepositories,
):
    owner_user_id: Union[int, float] = raw_data.owner_user_id
    name: str = raw_data.name
    description: str = raw_data.description
    url: str = raw_data.url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "url": url,
        "name": name,
        "description": description,
        "created_at_dt": created_at_dt,
        "owner_user_id": owner_user_id,
    }
    new_repositories = models.Repositories(**record_to_be_added)
    db.add(new_repositories)
    db.commit()
    db.refresh(new_repositories)
    repositories_inserted_record = new_repositories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"repositories_inserted_record": repositories_inserted_record},
    }
    return res


async def put_repositories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRepositoriesId,
):
    id: str = raw_data.id
    owner_user_id: Union[int, float] = raw_data.owner_user_id
    name: str = raw_data.name
    description: str = raw_data.description
    url: str = raw_data.url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Repositories)
    query = query.filter(and_(models.Repositories.id == id))
    repositories_edited_record = query.first()

    if repositories_edited_record:
        for key, value in {
            "id": id,
            "url": url,
            "name": name,
            "description": description,
            "created_at_dt": created_at_dt,
            "owner_user_id": owner_user_id,
        }.items():
            setattr(repositories_edited_record, key, value)

        db.commit()

        db.refresh(repositories_edited_record)

        repositories_edited_record = (
            repositories_edited_record.to_dict()
            if hasattr(repositories_edited_record, "to_dict")
            else vars(repositories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"repositories_edited_record": repositories_edited_record},
    }
    return res


async def delete_repositories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Repositories)
    query = query.filter(and_(models.Repositories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        repositories_deleted = record_to_delete.to_dict()
    else:
        repositories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"repositories_deleted": repositories_deleted},
    }
    return res


async def get_pull_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.PullRequests)

    pull_requests_all = query.all()
    pull_requests_all = (
        [new_data.to_dict() for new_data in pull_requests_all]
        if pull_requests_all
        else pull_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pull_requests_all": pull_requests_all},
    }
    return res


async def get_pull_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PullRequests)
    query = query.filter(and_(models.PullRequests.id == id))

    pull_requests_one = query.first()

    pull_requests_one = (
        (
            pull_requests_one.to_dict()
            if hasattr(pull_requests_one, "to_dict")
            else vars(pull_requests_one)
        )
        if pull_requests_one
        else pull_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pull_requests_one": pull_requests_one},
    }
    return res


async def post_pull_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostPullRequests,
):
    repository_id: Union[int, float] = raw_data.repository_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    source_branch: str = raw_data.source_branch
    target_branch: str = raw_data.target_branch
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    merged_at_dt: str = convert_to_datetime(raw_data.merged_at_dt)
    closed_at_dt: str = convert_to_datetime(raw_data.closed_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "description": description,
        "closed_at_dt": closed_at_dt,
        "merged_at_dt": merged_at_dt,
        "created_at_dt": created_at_dt,
        "repository_id": repository_id,
        "source_branch": source_branch,
        "target_branch": target_branch,
        "updated_at_dt": updated_at_dt,
        "author_user_id": author_user_id,
    }
    new_pull_requests = models.PullRequests(**record_to_be_added)
    db.add(new_pull_requests)
    db.commit()
    db.refresh(new_pull_requests)
    pull_requests_inserted_record = new_pull_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pull_requests_inserted_record": pull_requests_inserted_record},
    }
    return res


async def put_pull_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPullRequestsId,
):
    id: str = raw_data.id
    repository_id: Union[int, float] = raw_data.repository_id
    author_user_id: Union[int, float] = raw_data.author_user_id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    source_branch: str = raw_data.source_branch
    target_branch: str = raw_data.target_branch
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    merged_at_dt: str = convert_to_datetime(raw_data.merged_at_dt)
    closed_at_dt: str = convert_to_datetime(raw_data.closed_at_dt)

    query = db.query(models.PullRequests)
    query = query.filter(and_(models.PullRequests.id == id))
    pull_requests_edited_record = query.first()

    if pull_requests_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "description": description,
            "closed_at_dt": closed_at_dt,
            "merged_at_dt": merged_at_dt,
            "created_at_dt": created_at_dt,
            "repository_id": repository_id,
            "source_branch": source_branch,
            "target_branch": target_branch,
            "updated_at_dt": updated_at_dt,
            "author_user_id": author_user_id,
        }.items():
            setattr(pull_requests_edited_record, key, value)

        db.commit()

        db.refresh(pull_requests_edited_record)

        pull_requests_edited_record = (
            pull_requests_edited_record.to_dict()
            if hasattr(pull_requests_edited_record, "to_dict")
            else vars(pull_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pull_requests_edited_record": pull_requests_edited_record},
    }
    return res


async def post_user_invitations(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserInvitations,
):
    invited_by_user_id: Union[int, float] = raw_data.invited_by_user_id
    email: str = raw_data.email
    role: str = raw_data.role
    token: str = raw_data.token
    accepted: Union[int, float] = raw_data.accepted
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "email": email,
        "token": token,
        "accepted": accepted,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "invited_by_user_id": invited_by_user_id,
    }
    new_user_invitations = models.UserInvitations(**record_to_be_added)
    db.add(new_user_invitations)
    db.commit()
    db.refresh(new_user_invitations)
    user_invitations_inserted_record = new_user_invitations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_invitations_inserted_record": user_invitations_inserted_record},
    }
    return res


async def put_user_invitations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserInvitationsId,
):
    id: str = raw_data.id
    invited_by_user_id: Union[int, float] = raw_data.invited_by_user_id
    email: str = raw_data.email
    role: str = raw_data.role
    token: str = raw_data.token
    accepted: Union[int, float] = raw_data.accepted
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserInvitations)
    query = query.filter(and_(models.UserInvitations.id == id))
    user_invitations_edited_record = query.first()

    if user_invitations_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "email": email,
            "token": token,
            "accepted": accepted,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "invited_by_user_id": invited_by_user_id,
        }.items():
            setattr(user_invitations_edited_record, key, value)

        db.commit()

        db.refresh(user_invitations_edited_record)

        user_invitations_edited_record = (
            user_invitations_edited_record.to_dict()
            if hasattr(user_invitations_edited_record, "to_dict")
            else vars(user_invitations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_invitations_edited_record": user_invitations_edited_record},
    }
    return res


async def delete_user_invitations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserInvitations)
    query = query.filter(and_(models.UserInvitations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_invitations_deleted = record_to_delete.to_dict()
    else:
        user_invitations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_invitations_deleted": user_invitations_deleted},
    }
    return res


async def delete_pull_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PullRequests)
    query = query.filter(and_(models.PullRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pull_requests_deleted = record_to_delete.to_dict()
    else:
        pull_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pull_requests_deleted": pull_requests_deleted},
    }
    return res


async def post_pr_status_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrStatusHistory,
):
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    changed_by_user_id: Union[int, float] = raw_data.changed_by_user_id
    from_status: str = raw_data.from_status
    to_status: str = raw_data.to_status
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    record_to_be_added = {
        "to_status": to_status,
        "from_status": from_status,
        "changed_at_dt": changed_at_dt,
        "pull_request_id": pull_request_id,
        "changed_by_user_id": changed_by_user_id,
    }
    new_pr_status_history = models.PrStatusHistory(**record_to_be_added)
    db.add(new_pr_status_history)
    db.commit()
    db.refresh(new_pr_status_history)
    pr_status_history_inserted_record = new_pr_status_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "pr_status_history_inserted_record": pr_status_history_inserted_record
        },
    }
    return res


async def put_pr_status_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrStatusHistoryId,
):
    id: str = raw_data.id
    pull_request_id: Union[int, float] = raw_data.pull_request_id
    changed_by_user_id: Union[int, float] = raw_data.changed_by_user_id
    from_status: str = raw_data.from_status
    to_status: str = raw_data.to_status
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    query = db.query(models.PrStatusHistory)
    query = query.filter(and_(models.PrStatusHistory.id == id))
    pr_status_history_edited_record = query.first()

    if pr_status_history_edited_record:
        for key, value in {
            "id": id,
            "to_status": to_status,
            "from_status": from_status,
            "changed_at_dt": changed_at_dt,
            "pull_request_id": pull_request_id,
            "changed_by_user_id": changed_by_user_id,
        }.items():
            setattr(pr_status_history_edited_record, key, value)

        db.commit()

        db.refresh(pr_status_history_edited_record)

        pr_status_history_edited_record = (
            pr_status_history_edited_record.to_dict()
            if hasattr(pr_status_history_edited_record, "to_dict")
            else vars(pr_status_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_status_history_edited_record": pr_status_history_edited_record},
    }
    return res


async def delete_pr_status_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrStatusHistory)
    query = query.filter(and_(models.PrStatusHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pr_status_history_deleted = record_to_delete.to_dict()
    else:
        pr_status_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pr_status_history_deleted": pr_status_history_deleted},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJha3NoYW5zaHNzajVAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiZWE3ZDk3NDAzOWVlNGI4OWJlNDdkOTQ0ZTAxOWQ5MzciLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiQWtzaGFuc2hHdXNhaW4iLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODA5ODk0NjAsICJleHBpcnlfdGltZSI6IDE3ODA5ODk0NjB9x3Ocg_kzHqkj1cLxQ82i9y7sKGlleDkF-cH8B2LNesF-9vVwLepkkFeLtMoMpzpb9ROWxmPXYcysH7Sxj4HIBA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_b39189e40ea64ab78f559a08ac5c37a7",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """wN7OCrZEFBhZIKwE3ZnBOKJU2jqdK3v2nkZBthMLJYI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """wN7OCrZEFBhZIKwE3ZnBOKJU2jqdK3v2nkZBthMLJYI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res
