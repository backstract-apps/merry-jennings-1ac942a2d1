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


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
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
            """fyWm3EKHitFy6hDPMlZlTSolfLXSKrCZS71DrYgTUJo=""",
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


async def get_movies(
    request: Request,
    db: Session,
):

    query = db.query(models.Movies)

    movies_all = query.all()
    movies_all = (
        [new_data.to_dict() for new_data in movies_all] if movies_all else movies_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_all": movies_all},
    }
    return res


async def get_movie_genres(
    request: Request,
    db: Session,
):

    query = db.query(models.MovieGenres)

    movie_genres_all = query.all()
    movie_genres_all = (
        [new_data.to_dict() for new_data in movie_genres_all]
        if movie_genres_all
        else movie_genres_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_all": movie_genres_all},
    }
    return res


async def get_movie_genres_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MovieGenres)
    query = query.filter(and_(models.MovieGenres.id == id))

    movie_genres_one = query.first()

    movie_genres_one = (
        (
            movie_genres_one.to_dict()
            if hasattr(movie_genres_one, "to_dict")
            else vars(movie_genres_one)
        )
        if movie_genres_one
        else movie_genres_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_one": movie_genres_one},
    }
    return res


async def post_movie_genres(
    request: Request,
    db: Session,
    raw_data: schemas.PostMovieGenres,
):
    movie_id: Union[int, float] = raw_data.movie_id
    genre_name: str = raw_data.genre_name

    record_to_be_added = {"movie_id": movie_id, "genre_name": genre_name}
    new_movie_genres = models.MovieGenres(**record_to_be_added)
    db.add(new_movie_genres)
    db.commit()
    db.refresh(new_movie_genres)
    movie_genres_inserted_record = new_movie_genres.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_inserted_record": movie_genres_inserted_record},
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


async def get_theaters(
    request: Request,
    db: Session,
):

    query = db.query(models.Theaters)

    theaters_all = query.all()
    theaters_all = (
        [new_data.to_dict() for new_data in theaters_all]
        if theaters_all
        else theaters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"theaters_all": theaters_all},
    }
    return res


async def get_theaters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Theaters)
    query = query.filter(and_(models.Theaters.id == id))

    theaters_one = query.first()

    theaters_one = (
        (
            theaters_one.to_dict()
            if hasattr(theaters_one, "to_dict")
            else vars(theaters_one)
        )
        if theaters_one
        else theaters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"theaters_one": theaters_one},
    }
    return res


async def post_theaters(
    request: Request,
    db: Session,
    raw_data: schemas.PostTheaters,
):
    name: str = raw_data.name
    location: str = raw_data.location
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "location": location,
        "created_at_dt": created_at_dt,
    }
    new_theaters = models.Theaters(**record_to_be_added)
    db.add(new_theaters)
    db.commit()
    db.refresh(new_theaters)
    theaters_inserted_record = new_theaters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"theaters_inserted_record": theaters_inserted_record},
    }
    return res


async def put_theaters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTheatersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    location: str = raw_data.location
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Theaters)
    query = query.filter(and_(models.Theaters.id == id))
    theaters_edited_record = query.first()

    if theaters_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "location": location,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(theaters_edited_record, key, value)

        db.commit()

        db.refresh(theaters_edited_record)

        theaters_edited_record = (
            theaters_edited_record.to_dict()
            if hasattr(theaters_edited_record, "to_dict")
            else vars(theaters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"theaters_edited_record": theaters_edited_record},
    }
    return res


async def delete_theaters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Theaters)
    query = query.filter(and_(models.Theaters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        theaters_deleted = record_to_delete.to_dict()
    else:
        theaters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"theaters_deleted": theaters_deleted},
    }
    return res


async def get_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.Bookings)

    bookings_all = query.all()
    bookings_all = (
        [new_data.to_dict() for new_data in bookings_all]
        if bookings_all
        else bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_all": bookings_all},
    }
    return res


async def get_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    bookings_one = query.first()

    bookings_one = (
        (
            bookings_one.to_dict()
            if hasattr(bookings_one, "to_dict")
            else vars(bookings_one)
        )
        if bookings_one
        else bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_one": bookings_one},
    }
    return res


async def post_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookings,
):
    user_id: Union[int, float] = raw_data.user_id
    showtime_id: Union[int, float] = raw_data.showtime_id
    seats_selected: str = raw_data.seats_selected
    ticket_type: str = raw_data.ticket_type
    total_amount: float = raw_data.total_amount
    promo_code: str = raw_data.promo_code
    payment_status: str = raw_data.payment_status
    qr_code_url: str = raw_data.qr_code_url
    status: str = raw_data.status
    booked_at_dt: str = convert_to_datetime(raw_data.booked_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "promo_code": promo_code,
        "qr_code_url": qr_code_url,
        "showtime_id": showtime_id,
        "ticket_type": ticket_type,
        "booked_at_dt": booked_at_dt,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "payment_status": payment_status,
        "seats_selected": seats_selected,
    }
    new_bookings = models.Bookings(**record_to_be_added)
    db.add(new_bookings)
    db.commit()
    db.refresh(new_bookings)
    bookings_inserted_record = new_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_inserted_record": bookings_inserted_record},
    }
    return res


async def put_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    showtime_id: Union[int, float] = raw_data.showtime_id
    seats_selected: str = raw_data.seats_selected
    ticket_type: str = raw_data.ticket_type
    total_amount: float = raw_data.total_amount
    promo_code: str = raw_data.promo_code
    payment_status: str = raw_data.payment_status
    qr_code_url: str = raw_data.qr_code_url
    status: str = raw_data.status
    booked_at_dt: str = convert_to_datetime(raw_data.booked_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))
    bookings_edited_record = query.first()

    if bookings_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "promo_code": promo_code,
            "qr_code_url": qr_code_url,
            "showtime_id": showtime_id,
            "ticket_type": ticket_type,
            "booked_at_dt": booked_at_dt,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "payment_status": payment_status,
            "seats_selected": seats_selected,
        }.items():
            setattr(bookings_edited_record, key, value)

        db.commit()

        db.refresh(bookings_edited_record)

        bookings_edited_record = (
            bookings_edited_record.to_dict()
            if hasattr(bookings_edited_record, "to_dict")
            else vars(bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_edited_record": bookings_edited_record},
    }
    return res


async def delete_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Bookings)
    query = query.filter(and_(models.Bookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bookings_deleted = record_to_delete.to_dict()
    else:
        bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bookings_deleted": bookings_deleted},
    }
    return res


async def get_movie_cast(
    request: Request,
    db: Session,
):

    query = db.query(models.MovieCast)

    movie_cast_all = query.all()
    movie_cast_all = (
        [new_data.to_dict() for new_data in movie_cast_all]
        if movie_cast_all
        else movie_cast_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_cast_all": movie_cast_all},
    }
    return res


async def get_movie_cast_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MovieCast)
    query = query.filter(and_(models.MovieCast.id == id))

    movie_cast_one = query.first()

    movie_cast_one = (
        (
            movie_cast_one.to_dict()
            if hasattr(movie_cast_one, "to_dict")
            else vars(movie_cast_one)
        )
        if movie_cast_one
        else movie_cast_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_cast_one": movie_cast_one},
    }
    return res


async def post_movie_cast(
    request: Request,
    db: Session,
    raw_data: schemas.PostMovieCast,
):
    movie_id: Union[int, float] = raw_data.movie_id
    actor_name: str = raw_data.actor_name
    character_name: str = raw_data.character_name

    record_to_be_added = {
        "movie_id": movie_id,
        "actor_name": actor_name,
        "character_name": character_name,
    }
    new_movie_cast = models.MovieCast(**record_to_be_added)
    db.add(new_movie_cast)
    db.commit()
    db.refresh(new_movie_cast)
    movie_cast_inserted_record = new_movie_cast.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_cast_inserted_record": movie_cast_inserted_record},
    }
    return res


async def put_movie_cast_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMovieCastId,
):
    id: str = raw_data.id
    movie_id: Union[int, float] = raw_data.movie_id
    actor_name: str = raw_data.actor_name
    character_name: str = raw_data.character_name

    query = db.query(models.MovieCast)
    query = query.filter(and_(models.MovieCast.id == id))
    movie_cast_edited_record = query.first()

    if movie_cast_edited_record:
        for key, value in {
            "id": id,
            "movie_id": movie_id,
            "actor_name": actor_name,
            "character_name": character_name,
        }.items():
            setattr(movie_cast_edited_record, key, value)

        db.commit()

        db.refresh(movie_cast_edited_record)

        movie_cast_edited_record = (
            movie_cast_edited_record.to_dict()
            if hasattr(movie_cast_edited_record, "to_dict")
            else vars(movie_cast_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_cast_edited_record": movie_cast_edited_record},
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
    phone: str = raw_data.phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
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


async def get_movies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Movies)
    query = query.filter(and_(models.Movies.id == id))

    movies_one = query.first()

    movies_one = (
        (movies_one.to_dict() if hasattr(movies_one, "to_dict") else vars(movies_one))
        if movies_one
        else movies_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_one": movies_one},
    }
    return res


async def post_movies(
    request: Request,
    db: Session,
    raw_data: schemas.PostMovies,
):
    title: str = raw_data.title
    synopsis: str = raw_data.synopsis
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    poster_url: str = raw_data.poster_url
    trailer_url: str = raw_data.trailer_url
    language: str = raw_data.language
    release_date_dt: str = convert_to_datetime(raw_data.release_date_dt)
    rating: str = raw_data.rating
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "rating": rating,
        "status": status,
        "language": language,
        "synopsis": synopsis,
        "poster_url": poster_url,
        "trailer_url": trailer_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "release_date_dt": release_date_dt,
        "duration_minutes": duration_minutes,
    }
    new_movies = models.Movies(**record_to_be_added)
    db.add(new_movies)
    db.commit()
    db.refresh(new_movies)
    movies_inserted_record = new_movies.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_inserted_record": movies_inserted_record},
    }
    return res


async def put_movies_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMoviesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    synopsis: str = raw_data.synopsis
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    poster_url: str = raw_data.poster_url
    trailer_url: str = raw_data.trailer_url
    language: str = raw_data.language
    release_date_dt: str = convert_to_datetime(raw_data.release_date_dt)
    rating: str = raw_data.rating
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Movies)
    query = query.filter(and_(models.Movies.id == id))
    movies_edited_record = query.first()

    if movies_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "rating": rating,
            "status": status,
            "language": language,
            "synopsis": synopsis,
            "poster_url": poster_url,
            "trailer_url": trailer_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "release_date_dt": release_date_dt,
            "duration_minutes": duration_minutes,
        }.items():
            setattr(movies_edited_record, key, value)

        db.commit()

        db.refresh(movies_edited_record)

        movies_edited_record = (
            movies_edited_record.to_dict()
            if hasattr(movies_edited_record, "to_dict")
            else vars(movies_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_edited_record": movies_edited_record},
    }
    return res


async def delete_movies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Movies)
    query = query.filter(and_(models.Movies.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        movies_deleted = record_to_delete.to_dict()
    else:
        movies_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_deleted": movies_deleted},
    }
    return res


async def get_showtimes(
    request: Request,
    db: Session,
):

    query = db.query(models.Showtimes)

    showtimes_all = query.all()
    showtimes_all = (
        [new_data.to_dict() for new_data in showtimes_all]
        if showtimes_all
        else showtimes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"showtimes_all": showtimes_all},
    }
    return res


async def get_showtimes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Showtimes)
    query = query.filter(and_(models.Showtimes.id == id))

    showtimes_one = query.first()

    showtimes_one = (
        (
            showtimes_one.to_dict()
            if hasattr(showtimes_one, "to_dict")
            else vars(showtimes_one)
        )
        if showtimes_one
        else showtimes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"showtimes_one": showtimes_one},
    }
    return res


async def post_showtimes(
    request: Request,
    db: Session,
    raw_data: schemas.PostShowtimes,
):
    movie_id: Union[int, float] = raw_data.movie_id
    theater_id: Union[int, float] = raw_data.theater_id
    hall_name: str = raw_data.hall_name
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    format: str = raw_data.format
    total_seats: Union[int, float] = raw_data.total_seats
    available_seats: Union[int, float] = raw_data.available_seats
    base_price: float = raw_data.base_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "format": format,
        "movie_id": movie_id,
        "hall_name": hall_name,
        "base_price": base_price,
        "theater_id": theater_id,
        "total_seats": total_seats,
        "created_at_dt": created_at_dt,
        "start_time_dt": start_time_dt,
        "available_seats": available_seats,
    }
    new_showtimes = models.Showtimes(**record_to_be_added)
    db.add(new_showtimes)
    db.commit()
    db.refresh(new_showtimes)
    showtimes_inserted_record = new_showtimes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"showtimes_inserted_record": showtimes_inserted_record},
    }
    return res


async def put_showtimes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShowtimesId,
):
    id: str = raw_data.id
    movie_id: Union[int, float] = raw_data.movie_id
    theater_id: Union[int, float] = raw_data.theater_id
    hall_name: str = raw_data.hall_name
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    format: str = raw_data.format
    total_seats: Union[int, float] = raw_data.total_seats
    available_seats: Union[int, float] = raw_data.available_seats
    base_price: float = raw_data.base_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Showtimes)
    query = query.filter(and_(models.Showtimes.id == id))
    showtimes_edited_record = query.first()

    if showtimes_edited_record:
        for key, value in {
            "id": id,
            "format": format,
            "movie_id": movie_id,
            "hall_name": hall_name,
            "base_price": base_price,
            "theater_id": theater_id,
            "total_seats": total_seats,
            "created_at_dt": created_at_dt,
            "start_time_dt": start_time_dt,
            "available_seats": available_seats,
        }.items():
            setattr(showtimes_edited_record, key, value)

        db.commit()

        db.refresh(showtimes_edited_record)

        showtimes_edited_record = (
            showtimes_edited_record.to_dict()
            if hasattr(showtimes_edited_record, "to_dict")
            else vars(showtimes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"showtimes_edited_record": showtimes_edited_record},
    }
    return res


async def delete_showtimes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Showtimes)
    query = query.filter(and_(models.Showtimes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        showtimes_deleted = record_to_delete.to_dict()
    else:
        showtimes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"showtimes_deleted": showtimes_deleted},
    }
    return res


async def delete_movie_cast_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MovieCast)
    query = query.filter(and_(models.MovieCast.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        movie_cast_deleted = record_to_delete.to_dict()
    else:
        movie_cast_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_cast_deleted": movie_cast_deleted},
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

    secret_key = """fyWm3EKHitFy6hDPMlZlTSolfLXSKrCZS71DrYgTUJo="""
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


async def put_movie_genres_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMovieGenresId,
):
    id: str = raw_data.id
    movie_id: Union[int, float] = raw_data.movie_id
    genre_name: str = raw_data.genre_name

    query = db.query(models.MovieGenres)
    query = query.filter(and_(models.MovieGenres.id == id))
    movie_genres_edited_record = query.first()

    if movie_genres_edited_record:
        for key, value in {
            "id": id,
            "movie_id": movie_id,
            "genre_name": genre_name,
        }.items():
            setattr(movie_genres_edited_record, key, value)

        db.commit()

        db.refresh(movie_genres_edited_record)

        movie_genres_edited_record = (
            movie_genres_edited_record.to_dict()
            if hasattr(movie_genres_edited_record, "to_dict")
            else vars(movie_genres_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_edited_record": movie_genres_edited_record},
    }
    return res


async def delete_movie_genres_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MovieGenres)
    query = query.filter(and_(models.MovieGenres.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        movie_genres_deleted = record_to_delete.to_dict()
    else:
        movie_genres_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_deleted": movie_genres_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyZGFpcmZhbm1hcWJvb2wxMDIwMDVAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiMDg1YTFlOTQ1Zjk0NGY5N2I5ZGE3NWY4NDJkYzQ0NzAiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExNCIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiV2FyZGFJcmZhbiIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzUyNzA3MywgImV4cGlyeV90aW1lIjogMTc4MzUyNzA3M31n6HV7bGfLKJhQ7Tu5YKhg_ClQPoM1t1JN7h-SVJUbi8H63nxzTUXfzJCJZWmOjamnMROyYKKZfVTT-B0FzvMM",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_db546aa297a74090b62d6ab8196e5b00",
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

    secret_key = """fyWm3EKHitFy6hDPMlZlTSolfLXSKrCZS71DrYgTUJo="""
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
