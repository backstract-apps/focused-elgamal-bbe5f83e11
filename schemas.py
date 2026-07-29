from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BreathingExercises(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    technique_type: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    animation_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBreathingExercises(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    technique_type: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    animation_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BreathingLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    exercise_id: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadBreathingLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    exercise_id: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatMessages(BaseModel):
    session_id: Optional[Union[int, float]]=None
    sender_type: Optional[str]=None
    message_text: Optional[str]=None
    sent_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    session_id: Optional[Union[int, float]]=None
    sender_type: Optional[str]=None
    message_text: Optional[str]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChatSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    rating: Optional[Union[int, float]]=None


class ReadChatSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    rating: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class JournalEntries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    body_text: Optional[str]=None
    mood_tag: Optional[str]=None
    photo_url: Optional[str]=None
    is_locked: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadJournalEntries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    body_text: Optional[str]=None
    mood_tag: Optional[str]=None
    photo_url: Optional[str]=None
    is_locked: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MeditationSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_type: Optional[str]=None
    category: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadMeditationSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_type: Optional[str]=None
    category: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MoodLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    mood_emoji: Optional[str]=None
    mood_score: Optional[Union[int, float]]=None
    stress_score: Optional[Union[int, float]]=None
    energy_level: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    logged_at_dt: Optional[Any]=None


class ReadMoodLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    mood_emoji: Optional[str]=None
    mood_score: Optional[Union[int, float]]=None
    stress_score: Optional[Union[int, float]]=None
    energy_level: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    logged_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationSettings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    reminder_type: Optional[str]=None
    is_enabled: Optional[Union[int, float]]=None
    reminder_time: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadNotificationSettings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    reminder_type: Optional[str]=None
    is_enabled: Optional[Union[int, float]]=None
    reminder_time: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SupportContacts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: Optional[str]=None
    phone_number: Optional[str]=None
    relationship: Optional[str]=None
    is_crisis_line: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSupportContacts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: Optional[str]=None
    phone_number: Optional[str]=None
    relationship: Optional[str]=None
    is_crisis_line: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    wellness_goals: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    wellness_goals: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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




class PostMoodLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    mood_emoji: Optional[str]=None
    mood_score: Optional[Union[int, float]]=None
    stress_score: Optional[Union[int, float]]=None
    energy_level: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    logged_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMoodLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    mood_emoji: Optional[str]=None
    mood_score: Optional[Union[int, float]]=None
    stress_score: Optional[Union[int, float]]=None
    energy_level: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    logged_at_dt: Optional[str]=None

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



class PostJournalEntries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    body_text: Optional[str]=None
    mood_tag: Optional[str]=None
    photo_url: Optional[str]=None
    is_locked: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutJournalEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: Optional[str]=None
    body_text: Optional[str]=None
    mood_tag: Optional[str]=None
    photo_url: Optional[str]=None
    is_locked: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSupportContacts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: Optional[str]=None
    phone_number: Optional[str]=None
    relationship: Optional[str]=None
    is_crisis_line: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSupportContactsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    name: Optional[str]=None
    phone_number: Optional[str]=None
    relationship: Optional[str]=None
    is_crisis_line: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    rating: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutChatSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    rating: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostBreathingExercises(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    technique_type: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    animation_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBreathingExercisesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: Optional[str]=None
    description: Optional[str]=None
    technique_type: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    animation_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostNotificationSettings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    reminder_type: Optional[str]=None
    is_enabled: Optional[Union[int, float]]=None
    reminder_time: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    reminder_type: Optional[str]=None
    is_enabled: Optional[Union[int, float]]=None
    reminder_time: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    wellness_goals: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    avatar_url: Optional[str]=None
    wellness_goals: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChatMessages(BaseModel):
    session_id: Optional[Union[int, float]]=None
    sender_type: Optional[str]=None
    message_text: Optional[str]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Optional[Union[int, float]]=None
    sender_type: Optional[str]=None
    message_text: Optional[str]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMeditationSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_type: Optional[str]=None
    category: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMeditationSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    session_type: Optional[str]=None
    category: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBreathingLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    exercise_id: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBreathingLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    exercise_id: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetMoodLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_mood_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMoodLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_mood_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetJournalEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_journal_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteJournalEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_journal_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSupportContactsIdQueryParams(BaseModel):
    """Query parameter validation for get_support_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSupportContactsIdQueryParams(BaseModel):
    """Query parameter validation for delete_support_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBreathingExercisesIdQueryParams(BaseModel):
    """Query parameter validation for get_breathing_exercises_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBreathingExercisesIdQueryParams(BaseModel):
    """Query parameter validation for delete_breathing_exercises_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMeditationSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_meditation_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMeditationSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_meditation_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBreathingLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_breathing_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBreathingLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_breathing_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
