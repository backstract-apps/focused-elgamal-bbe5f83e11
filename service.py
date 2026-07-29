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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_mood_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.MoodLogs)

    mood_logs_all = query.all()
    mood_logs_all = (
        [new_data.to_dict() for new_data in mood_logs_all]
        if mood_logs_all
        else mood_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_logs_all": mood_logs_all},
    }
    return res


async def get_mood_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MoodLogs)
    query = query.filter(and_(models.MoodLogs.id == id))

    mood_logs_one = query.first()

    mood_logs_one = (
        (
            mood_logs_one.to_dict()
            if hasattr(mood_logs_one, "to_dict")
            else vars(mood_logs_one)
        )
        if mood_logs_one
        else mood_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_logs_one": mood_logs_one},
    }
    return res


async def post_mood_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostMoodLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    mood_emoji: str = raw_data.mood_emoji
    mood_score: Union[int, float] = raw_data.mood_score
    stress_score: Union[int, float] = raw_data.stress_score
    energy_level: Union[int, float] = raw_data.energy_level
    notes: str = raw_data.notes
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "mood_emoji": mood_emoji,
        "mood_score": mood_score,
        "energy_level": energy_level,
        "logged_at_dt": logged_at_dt,
        "stress_score": stress_score,
    }
    new_mood_logs = models.MoodLogs(**record_to_be_added)
    db.add(new_mood_logs)
    db.commit()
    db.refresh(new_mood_logs)
    mood_logs_inserted_record = new_mood_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_logs_inserted_record": mood_logs_inserted_record},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICIyNGprMWEwNWswQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImY2YjU2N2YyMWZhYzRjNzE4MGNlMDlkMzE2NmU4YTQxIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlJha2VzaEthbm5hIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg1OTUxNjMxLCAiZXhwaXJ5X3RpbWUiOiAxNzg1OTUxNjMxfe_ay0tJrCfLMeruuiInQokSiWfKqOG5fOY_babimgUrQcQFDcZ5-Nz2czDlAIbHS-u1b9-s8DL3w5NU65ZtDQ8",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_9793f569783e4c44aa40009649870ee0",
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


async def put_mood_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMoodLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    mood_emoji: str = raw_data.mood_emoji
    mood_score: Union[int, float] = raw_data.mood_score
    stress_score: Union[int, float] = raw_data.stress_score
    energy_level: Union[int, float] = raw_data.energy_level
    notes: str = raw_data.notes
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    query = db.query(models.MoodLogs)
    query = query.filter(and_(models.MoodLogs.id == id))
    mood_logs_edited_record = query.first()

    if mood_logs_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "mood_emoji": mood_emoji,
            "mood_score": mood_score,
            "energy_level": energy_level,
            "logged_at_dt": logged_at_dt,
            "stress_score": stress_score,
        }.items():
            setattr(mood_logs_edited_record, key, value)

        db.commit()

        db.refresh(mood_logs_edited_record)

        mood_logs_edited_record = (
            mood_logs_edited_record.to_dict()
            if hasattr(mood_logs_edited_record, "to_dict")
            else vars(mood_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_logs_edited_record": mood_logs_edited_record},
    }
    return res


async def delete_mood_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MoodLogs)
    query = query.filter(and_(models.MoodLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        mood_logs_deleted = record_to_delete.to_dict()
    else:
        mood_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"mood_logs_deleted": mood_logs_deleted},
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


async def get_journal_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.JournalEntries)

    journal_entries_all = query.all()
    journal_entries_all = (
        [new_data.to_dict() for new_data in journal_entries_all]
        if journal_entries_all
        else journal_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_all": journal_entries_all},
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


async def get_support_contacts(
    request: Request,
    db: Session,
):

    query = db.query(models.SupportContacts)

    support_contacts_all = query.all()
    support_contacts_all = (
        [new_data.to_dict() for new_data in support_contacts_all]
        if support_contacts_all
        else support_contacts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_contacts_all": support_contacts_all},
    }
    return res


async def get_journal_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JournalEntries)
    query = query.filter(and_(models.JournalEntries.id == id))

    journal_entries_one = query.first()

    journal_entries_one = (
        (
            journal_entries_one.to_dict()
            if hasattr(journal_entries_one, "to_dict")
            else vars(journal_entries_one)
        )
        if journal_entries_one
        else journal_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_one": journal_entries_one},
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


async def post_journal_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostJournalEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body_text: str = raw_data.body_text
    mood_tag: str = raw_data.mood_tag
    photo_url: str = raw_data.photo_url
    is_locked: Union[int, float] = raw_data.is_locked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "mood_tag": mood_tag,
        "body_text": body_text,
        "is_locked": is_locked,
        "photo_url": photo_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_journal_entries = models.JournalEntries(**record_to_be_added)
    db.add(new_journal_entries)
    db.commit()
    db.refresh(new_journal_entries)
    journal_entries_inserted_record = new_journal_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_inserted_record": journal_entries_inserted_record},
    }
    return res


async def put_journal_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutJournalEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body_text: str = raw_data.body_text
    mood_tag: str = raw_data.mood_tag
    photo_url: str = raw_data.photo_url
    is_locked: Union[int, float] = raw_data.is_locked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.JournalEntries)
    query = query.filter(and_(models.JournalEntries.id == id))
    journal_entries_edited_record = query.first()

    if journal_entries_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "mood_tag": mood_tag,
            "body_text": body_text,
            "is_locked": is_locked,
            "photo_url": photo_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(journal_entries_edited_record, key, value)

        db.commit()

        db.refresh(journal_entries_edited_record)

        journal_entries_edited_record = (
            journal_entries_edited_record.to_dict()
            if hasattr(journal_entries_edited_record, "to_dict")
            else vars(journal_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_edited_record": journal_entries_edited_record},
    }
    return res


async def delete_journal_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JournalEntries)
    query = query.filter(and_(models.JournalEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        journal_entries_deleted = record_to_delete.to_dict()
    else:
        journal_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"journal_entries_deleted": journal_entries_deleted},
    }
    return res


async def get_support_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupportContacts)
    query = query.filter(and_(models.SupportContacts.id == id))

    support_contacts_one = query.first()

    support_contacts_one = (
        (
            support_contacts_one.to_dict()
            if hasattr(support_contacts_one, "to_dict")
            else vars(support_contacts_one)
        )
        if support_contacts_one
        else support_contacts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_contacts_one": support_contacts_one},
    }
    return res


async def post_support_contacts(
    request: Request,
    db: Session,
    raw_data: schemas.PostSupportContacts,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    relationship: str = raw_data.relationship
    is_crisis_line: Union[int, float] = raw_data.is_crisis_line
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "phone_number": phone_number,
        "relationship": relationship,
        "created_at_dt": created_at_dt,
        "is_crisis_line": is_crisis_line,
    }
    new_support_contacts = models.SupportContacts(**record_to_be_added)
    db.add(new_support_contacts)
    db.commit()
    db.refresh(new_support_contacts)
    support_contacts_inserted_record = new_support_contacts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_contacts_inserted_record": support_contacts_inserted_record},
    }
    return res


async def put_support_contacts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSupportContactsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone_number: str = raw_data.phone_number
    relationship: str = raw_data.relationship
    is_crisis_line: Union[int, float] = raw_data.is_crisis_line
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SupportContacts)
    query = query.filter(and_(models.SupportContacts.id == id))
    support_contacts_edited_record = query.first()

    if support_contacts_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "phone_number": phone_number,
            "relationship": relationship,
            "created_at_dt": created_at_dt,
            "is_crisis_line": is_crisis_line,
        }.items():
            setattr(support_contacts_edited_record, key, value)

        db.commit()

        db.refresh(support_contacts_edited_record)

        support_contacts_edited_record = (
            support_contacts_edited_record.to_dict()
            if hasattr(support_contacts_edited_record, "to_dict")
            else vars(support_contacts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_contacts_edited_record": support_contacts_edited_record},
    }
    return res


async def delete_support_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupportContacts)
    query = query.filter(and_(models.SupportContacts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        support_contacts_deleted = record_to_delete.to_dict()
    else:
        support_contacts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_contacts_deleted": support_contacts_deleted},
    }
    return res


async def get_breathing_exercises(
    request: Request,
    db: Session,
):

    query = db.query(models.BreathingExercises)

    breathing_exercises_all = query.all()
    breathing_exercises_all = (
        [new_data.to_dict() for new_data in breathing_exercises_all]
        if breathing_exercises_all
        else breathing_exercises_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"breathing_exercises_all": breathing_exercises_all},
    }
    return res


async def get_chat_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatSessions)

    chat_sessions_all = query.all()
    chat_sessions_all = (
        [new_data.to_dict() for new_data in chat_sessions_all]
        if chat_sessions_all
        else chat_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_all": chat_sessions_all},
    }
    return res


async def get_chat_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatSessions)
    query = query.filter(and_(models.ChatSessions.id == id))

    chat_sessions_one = query.first()

    chat_sessions_one = (
        (
            chat_sessions_one.to_dict()
            if hasattr(chat_sessions_one, "to_dict")
            else vars(chat_sessions_one)
        )
        if chat_sessions_one
        else chat_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_one": chat_sessions_one},
    }
    return res


async def post_chat_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    rating: Union[int, float] = raw_data.rating

    record_to_be_added = {
        "rating": rating,
        "user_id": user_id,
        "ended_at_dt": ended_at_dt,
        "started_at_dt": started_at_dt,
    }
    new_chat_sessions = models.ChatSessions(**record_to_be_added)
    db.add(new_chat_sessions)
    db.commit()
    db.refresh(new_chat_sessions)
    chat_sessions_inserted_record = new_chat_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_inserted_record": chat_sessions_inserted_record},
    }
    return res


async def put_chat_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    rating: Union[int, float] = raw_data.rating

    query = db.query(models.ChatSessions)
    query = query.filter(and_(models.ChatSessions.id == id))
    chat_sessions_edited_record = query.first()

    if chat_sessions_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "user_id": user_id,
            "ended_at_dt": ended_at_dt,
            "started_at_dt": started_at_dt,
        }.items():
            setattr(chat_sessions_edited_record, key, value)

        db.commit()

        db.refresh(chat_sessions_edited_record)

        chat_sessions_edited_record = (
            chat_sessions_edited_record.to_dict()
            if hasattr(chat_sessions_edited_record, "to_dict")
            else vars(chat_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_edited_record": chat_sessions_edited_record},
    }
    return res


async def get_breathing_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.BreathingLogs)

    breathing_logs_all = query.all()
    breathing_logs_all = (
        [new_data.to_dict() for new_data in breathing_logs_all]
        if breathing_logs_all
        else breathing_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"breathing_logs_all": breathing_logs_all},
    }
    return res


async def get_breathing_exercises_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BreathingExercises)
    query = query.filter(and_(models.BreathingExercises.id == id))

    breathing_exercises_one = query.first()

    breathing_exercises_one = (
        (
            breathing_exercises_one.to_dict()
            if hasattr(breathing_exercises_one, "to_dict")
            else vars(breathing_exercises_one)
        )
        if breathing_exercises_one
        else breathing_exercises_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"breathing_exercises_one": breathing_exercises_one},
    }
    return res


async def post_breathing_exercises(
    request: Request,
    db: Session,
    raw_data: schemas.PostBreathingExercises,
):
    title: str = raw_data.title
    description: str = raw_data.description
    technique_type: str = raw_data.technique_type
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    animation_url: str = raw_data.animation_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "description": description,
        "animation_url": animation_url,
        "created_at_dt": created_at_dt,
        "technique_type": technique_type,
        "duration_seconds": duration_seconds,
    }
    new_breathing_exercises = models.BreathingExercises(**record_to_be_added)
    db.add(new_breathing_exercises)
    db.commit()
    db.refresh(new_breathing_exercises)
    breathing_exercises_inserted_record = new_breathing_exercises.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "breathing_exercises_inserted_record": breathing_exercises_inserted_record
        },
    }
    return res


async def put_breathing_exercises_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBreathingExercisesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    technique_type: str = raw_data.technique_type
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    animation_url: str = raw_data.animation_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BreathingExercises)
    query = query.filter(and_(models.BreathingExercises.id == id))
    breathing_exercises_edited_record = query.first()

    if breathing_exercises_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "description": description,
            "animation_url": animation_url,
            "created_at_dt": created_at_dt,
            "technique_type": technique_type,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(breathing_exercises_edited_record, key, value)

        db.commit()

        db.refresh(breathing_exercises_edited_record)

        breathing_exercises_edited_record = (
            breathing_exercises_edited_record.to_dict()
            if hasattr(breathing_exercises_edited_record, "to_dict")
            else vars(breathing_exercises_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "breathing_exercises_edited_record": breathing_exercises_edited_record
        },
    }
    return res


async def delete_breathing_exercises_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BreathingExercises)
    query = query.filter(and_(models.BreathingExercises.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        breathing_exercises_deleted = record_to_delete.to_dict()
    else:
        breathing_exercises_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"breathing_exercises_deleted": breathing_exercises_deleted},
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

    secret_key = """LYOb98OJPk3rfgKJKNtfpyiSsk3lmnJoK7b9YdPT3vc="""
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


async def delete_chat_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatSessions)
    query = query.filter(and_(models.ChatSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_sessions_deleted = record_to_delete.to_dict()
    else:
        chat_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_sessions_deleted": chat_sessions_deleted},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def get_meditation_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.MeditationSessions)

    meditation_sessions_all = query.all()
    meditation_sessions_all = (
        [new_data.to_dict() for new_data in meditation_sessions_all]
        if meditation_sessions_all
        else meditation_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meditation_sessions_all": meditation_sessions_all},
    }
    return res


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_notification_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationSettings)

    notification_settings_all = query.all()
    notification_settings_all = (
        [new_data.to_dict() for new_data in notification_settings_all]
        if notification_settings_all
        else notification_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_settings_all": notification_settings_all},
    }
    return res


async def get_notification_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationSettings)
    query = query.filter(and_(models.NotificationSettings.id == id))

    notification_settings_one = query.first()

    notification_settings_one = (
        (
            notification_settings_one.to_dict()
            if hasattr(notification_settings_one, "to_dict")
            else vars(notification_settings_one)
        )
        if notification_settings_one
        else notification_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_settings_one": notification_settings_one},
    }
    return res


async def post_notification_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    reminder_type: str = raw_data.reminder_type
    is_enabled: Union[int, float] = raw_data.is_enabled
    reminder_time: str = convert_to_datetime(raw_data.reminder_time)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_enabled": is_enabled,
        "reminder_time": reminder_time,
        "reminder_type": reminder_type,
        "updated_at_dt": updated_at_dt,
    }
    new_notification_settings = models.NotificationSettings(**record_to_be_added)
    db.add(new_notification_settings)
    db.commit()
    db.refresh(new_notification_settings)
    notification_settings_inserted_record = new_notification_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_settings_inserted_record": notification_settings_inserted_record
        },
    }
    return res


async def put_notification_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    reminder_type: str = raw_data.reminder_type
    is_enabled: Union[int, float] = raw_data.is_enabled
    reminder_time: str = convert_to_datetime(raw_data.reminder_time)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationSettings)
    query = query.filter(and_(models.NotificationSettings.id == id))
    notification_settings_edited_record = query.first()

    if notification_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_enabled": is_enabled,
            "reminder_time": reminder_time,
            "reminder_type": reminder_type,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(notification_settings_edited_record, key, value)

        db.commit()

        db.refresh(notification_settings_edited_record)

        notification_settings_edited_record = (
            notification_settings_edited_record.to_dict()
            if hasattr(notification_settings_edited_record, "to_dict")
            else vars(notification_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_settings_edited_record": notification_settings_edited_record
        },
    }
    return res


async def delete_notification_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationSettings)
    query = query.filter(and_(models.NotificationSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_settings_deleted = record_to_delete.to_dict()
    else:
        notification_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_settings_deleted": notification_settings_deleted},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    wellness_goals: str = raw_data.wellness_goals
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "wellness_goals": wellness_goals,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    wellness_goals: str = raw_data.wellness_goals
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "wellness_goals": wellness_goals,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    session_id: Union[int, float] = raw_data.session_id
    sender_type: str = raw_data.sender_type
    message_text: str = raw_data.message_text
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "sent_at_dt": sent_at_dt,
        "session_id": session_id,
        "sender_type": sender_type,
        "message_text": message_text,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    sender_type: str = raw_data.sender_type
    message_text: str = raw_data.message_text
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "sent_at_dt": sent_at_dt,
            "session_id": session_id,
            "sender_type": sender_type,
            "message_text": message_text,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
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

    secret_key = """LYOb98OJPk3rfgKJKNtfpyiSsk3lmnJoK7b9YdPT3vc="""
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


async def get_meditation_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MeditationSessions)
    query = query.filter(and_(models.MeditationSessions.id == id))

    meditation_sessions_one = query.first()

    meditation_sessions_one = (
        (
            meditation_sessions_one.to_dict()
            if hasattr(meditation_sessions_one, "to_dict")
            else vars(meditation_sessions_one)
        )
        if meditation_sessions_one
        else meditation_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meditation_sessions_one": meditation_sessions_one},
    }
    return res


async def post_meditation_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMeditationSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    session_type: str = raw_data.session_type
    category: str = raw_data.category
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "category": category,
        "session_type": session_type,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
        "duration_minutes": duration_minutes,
    }
    new_meditation_sessions = models.MeditationSessions(**record_to_be_added)
    db.add(new_meditation_sessions)
    db.commit()
    db.refresh(new_meditation_sessions)
    meditation_sessions_inserted_record = new_meditation_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "meditation_sessions_inserted_record": meditation_sessions_inserted_record
        },
    }
    return res


async def put_meditation_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMeditationSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_type: str = raw_data.session_type
    category: str = raw_data.category
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MeditationSessions)
    query = query.filter(and_(models.MeditationSessions.id == id))
    meditation_sessions_edited_record = query.first()

    if meditation_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "category": category,
            "session_type": session_type,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
            "duration_minutes": duration_minutes,
        }.items():
            setattr(meditation_sessions_edited_record, key, value)

        db.commit()

        db.refresh(meditation_sessions_edited_record)

        meditation_sessions_edited_record = (
            meditation_sessions_edited_record.to_dict()
            if hasattr(meditation_sessions_edited_record, "to_dict")
            else vars(meditation_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "meditation_sessions_edited_record": meditation_sessions_edited_record
        },
    }
    return res


async def delete_meditation_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MeditationSessions)
    query = query.filter(and_(models.MeditationSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        meditation_sessions_deleted = record_to_delete.to_dict()
    else:
        meditation_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"meditation_sessions_deleted": meditation_sessions_deleted},
    }
    return res


async def get_breathing_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BreathingLogs)
    query = query.filter(and_(models.BreathingLogs.id == id))

    breathing_logs_one = query.first()

    breathing_logs_one = (
        (
            breathing_logs_one.to_dict()
            if hasattr(breathing_logs_one, "to_dict")
            else vars(breathing_logs_one)
        )
        if breathing_logs_one
        else breathing_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"breathing_logs_one": breathing_logs_one},
    }
    return res


async def post_breathing_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostBreathingLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    exercise_id: Union[int, float] = raw_data.exercise_id
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "exercise_id": exercise_id,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_breathing_logs = models.BreathingLogs(**record_to_be_added)
    db.add(new_breathing_logs)
    db.commit()
    db.refresh(new_breathing_logs)
    breathing_logs_inserted_record = new_breathing_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"breathing_logs_inserted_record": breathing_logs_inserted_record},
    }
    return res


async def put_breathing_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBreathingLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    exercise_id: Union[int, float] = raw_data.exercise_id
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BreathingLogs)
    query = query.filter(and_(models.BreathingLogs.id == id))
    breathing_logs_edited_record = query.first()

    if breathing_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "exercise_id": exercise_id,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(breathing_logs_edited_record, key, value)

        db.commit()

        db.refresh(breathing_logs_edited_record)

        breathing_logs_edited_record = (
            breathing_logs_edited_record.to_dict()
            if hasattr(breathing_logs_edited_record, "to_dict")
            else vars(breathing_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"breathing_logs_edited_record": breathing_logs_edited_record},
    }
    return res


async def delete_breathing_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BreathingLogs)
    query = query.filter(and_(models.BreathingLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        breathing_logs_deleted = record_to_delete.to_dict()
    else:
        breathing_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"breathing_logs_deleted": breathing_logs_deleted},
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
            """LYOb98OJPk3rfgKJKNtfpyiSsk3lmnJoK7b9YdPT3vc=""",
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
