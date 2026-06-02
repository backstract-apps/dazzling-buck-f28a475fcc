from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Notifications(BaseModel):
    user_id: int
    pull_request_id: Optional[Union[int, float]]=None
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    pull_request_id: Optional[Union[int, float]]=None
    message: str
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrComments(BaseModel):
    pull_request_id: int
    author_user_id: int
    body: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPrComments(BaseModel):
    pull_request_id: int
    author_user_id: int
    body: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrCommits(BaseModel):
    pull_request_id: int
    commit_hash: str
    message: Optional[str]=None
    committed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadPrCommits(BaseModel):
    pull_request_id: int
    commit_hash: str
    message: Optional[str]=None
    committed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrStatusHistory(BaseModel):
    pull_request_id: int
    changed_by_user_id: int
    from_status: Optional[str]=None
    to_status: str
    changed_at_dt: Optional[Any]=None


class ReadPrStatusHistory(BaseModel):
    pull_request_id: int
    changed_by_user_id: int
    from_status: Optional[str]=None
    to_status: str
    changed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PullRequests(BaseModel):
    repository_id: int
    author_user_id: int
    title: str
    description: Optional[str]=None
    status: str
    source_branch: str
    target_branch: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    merged_at_dt: Optional[Any]=None
    closed_at_dt: Optional[Any]=None


class ReadPullRequests(BaseModel):
    repository_id: int
    author_user_id: int
    title: str
    description: Optional[str]=None
    status: str
    source_branch: str
    target_branch: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    merged_at_dt: Optional[Any]=None
    closed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Repositories(BaseModel):
    owner_user_id: int
    name: str
    description: Optional[str]=None
    url: str
    created_at_dt: Optional[Any]=None


class ReadRepositories(BaseModel):
    owner_user_id: int
    name: str
    description: Optional[str]=None
    url: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RepositoryMembers(BaseModel):
    repository_id: int
    user_id: int
    granted_by_user_id: int
    granted_at_dt: Optional[Any]=None


class ReadRepositoryMembers(BaseModel):
    repository_id: int
    user_id: int
    granted_by_user_id: int
    granted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    pull_request_id: int
    reviewer_user_id: int
    status: str
    comment: Optional[str]=None
    reviewed_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    pull_request_id: int
    reviewer_user_id: int
    status: str
    comment: Optional[str]=None
    reviewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserInvitations(BaseModel):
    invited_by_user_id: int
    email: str
    role: str
    token: str
    accepted: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadUserInvitations(BaseModel):
    invited_by_user_id: int
    email: str
    role: str
    token: str
    accepted: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    pull_request_id: Optional[Union[int, float]]=None
    message: str = Field(..., max_length=500)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    pull_request_id: Optional[Union[int, float]]=None
    message: str = Field(..., max_length=500)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    pull_request_id: Union[int, float] = Field(...)
    reviewer_user_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=25)
    comment: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    pull_request_id: Union[int, float] = Field(...)
    reviewer_user_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=25)
    comment: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrCommits(BaseModel):
    pull_request_id: Union[int, float] = Field(...)
    commit_hash: str = Field(..., max_length=64)
    message: Optional[str]=None
    committed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrCommitsId(BaseModel):
    id: str = Field(..., max_length=100)
    pull_request_id: Union[int, float] = Field(...)
    commit_hash: str = Field(..., max_length=64)
    message: Optional[str]=None
    committed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRepositoryMembers(BaseModel):
    repository_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    granted_by_user_id: Union[int, float] = Field(...)
    granted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRepositoryMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    repository_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    granted_by_user_id: Union[int, float] = Field(...)
    granted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrComments(BaseModel):
    pull_request_id: Union[int, float] = Field(...)
    author_user_id: Union[int, float] = Field(...)
    body: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrCommentsId(BaseModel):
    id: str = Field(..., max_length=100)
    pull_request_id: Union[int, float] = Field(...)
    author_user_id: Union[int, float] = Field(...)
    body: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRepositories(BaseModel):
    owner_user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    url: str = Field(..., max_length=500)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRepositoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    owner_user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    url: str = Field(..., max_length=500)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPullRequests(BaseModel):
    repository_id: Union[int, float] = Field(...)
    author_user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=20)
    source_branch: str = Field(..., max_length=100)
    target_branch: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None
    merged_at_dt: Optional[str]=None
    closed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPullRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    repository_id: Union[int, float] = Field(...)
    author_user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    status: str = Field(..., max_length=20)
    source_branch: str = Field(..., max_length=100)
    target_branch: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None
    merged_at_dt: Optional[str]=None
    closed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserInvitations(BaseModel):
    invited_by_user_id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    role: str = Field(..., max_length=20)
    token: str = Field(..., max_length=255)
    accepted: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserInvitationsId(BaseModel):
    id: str = Field(..., max_length=100)
    invited_by_user_id: Union[int, float] = Field(...)
    email: str = Field(..., max_length=255)
    role: str = Field(..., max_length=20)
    token: str = Field(..., max_length=255)
    accepted: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrStatusHistory(BaseModel):
    pull_request_id: Union[int, float] = Field(...)
    changed_by_user_id: Union[int, float] = Field(...)
    from_status: Optional[str]=None
    to_status: str = Field(..., max_length=20)
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrStatusHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    pull_request_id: Union[int, float] = Field(...)
    changed_by_user_id: Union[int, float] = Field(...)
    from_status: Optional[str]=None
    to_status: str = Field(..., max_length=20)
    changed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPrStatusHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_pr_status_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserInvitationsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_invitations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrCommitsIdQueryParams(BaseModel):
    """Query parameter validation for get_pr_commits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRepositoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_repositories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRepositoryMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_repository_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRepositoryMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_repository_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_pr_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_pr_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrCommitsIdQueryParams(BaseModel):
    """Query parameter validation for delete_pr_commits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRepositoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_repositories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPullRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_pull_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserInvitationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_invitations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePullRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_pull_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrStatusHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_pr_status_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
