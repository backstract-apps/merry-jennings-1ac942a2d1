from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Bookings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    showtime_id: Optional[Union[int, float]]=None
    seats_selected: Optional[str]=None
    ticket_type: Optional[str]=None
    total_amount: Optional[float]=None
    promo_code: Optional[str]=None
    payment_status: Optional[str]=None
    qr_code_url: Optional[str]=None
    status: Optional[str]=None
    booked_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadBookings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    showtime_id: Optional[Union[int, float]]=None
    seats_selected: Optional[str]=None
    ticket_type: Optional[str]=None
    total_amount: Optional[float]=None
    promo_code: Optional[str]=None
    payment_status: Optional[str]=None
    qr_code_url: Optional[str]=None
    status: Optional[str]=None
    booked_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MovieCast(BaseModel):
    movie_id: Optional[Union[int, float]]=None
    actor_name: Optional[str]=None
    character_name: Optional[str]=None


class ReadMovieCast(BaseModel):
    movie_id: Optional[Union[int, float]]=None
    actor_name: Optional[str]=None
    character_name: Optional[str]=None
    class Config:
        from_attributes = True


class MovieGenres(BaseModel):
    movie_id: Optional[Union[int, float]]=None
    genre_name: Optional[str]=None


class ReadMovieGenres(BaseModel):
    movie_id: Optional[Union[int, float]]=None
    genre_name: Optional[str]=None
    class Config:
        from_attributes = True


class Movies(BaseModel):
    title: str
    synopsis: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    poster_url: Optional[str]=None
    trailer_url: Optional[str]=None
    language: Optional[str]=None
    release_date_dt: Optional[Any]=None
    rating: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMovies(BaseModel):
    title: str
    synopsis: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    poster_url: Optional[str]=None
    trailer_url: Optional[str]=None
    language: Optional[str]=None
    release_date_dt: Optional[Any]=None
    rating: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Showtimes(BaseModel):
    movie_id: Optional[Union[int, float]]=None
    theater_id: Optional[Union[int, float]]=None
    hall_name: Optional[str]=None
    start_time_dt: Any
    format: Optional[str]=None
    total_seats: Optional[Union[int, float]]=None
    available_seats: Optional[Union[int, float]]=None
    base_price: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadShowtimes(BaseModel):
    movie_id: Optional[Union[int, float]]=None
    theater_id: Optional[Union[int, float]]=None
    hall_name: Optional[str]=None
    start_time_dt: Any
    format: Optional[str]=None
    total_seats: Optional[Union[int, float]]=None
    available_seats: Optional[Union[int, float]]=None
    base_price: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Theaters(BaseModel):
    name: str
    location: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadTheaters(BaseModel):
    name: str
    location: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone: Optional[str]=None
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




class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMovieGenres(BaseModel):
    movie_id: Optional[int]=None
    genre_name: Optional[str]=None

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



class PostTheaters(BaseModel):
    name: str = Field(..., max_length=255)
    location: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTheatersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    location: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    showtime_id: Optional[Union[int, float]]=None
    seats_selected: Optional[str]=None
    ticket_type: Optional[str]=None
    total_amount: Optional[Any]=None
    promo_code: Optional[str]=None
    payment_status: Optional[str]=None
    qr_code_url: Optional[str]=None
    status: Optional[str]=None
    booked_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    showtime_id: Optional[Union[int, float]]=None
    seats_selected: Optional[str]=None
    ticket_type: Optional[str]=None
    total_amount: Optional[Any]=None
    promo_code: Optional[str]=None
    payment_status: Optional[str]=None
    qr_code_url: Optional[str]=None
    status: Optional[str]=None
    booked_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMovieCast(BaseModel):
    movie_id: Optional[Union[int, float]]=None
    actor_name: Optional[str]=None
    character_name: Optional[str]=None

    class Config:
        from_attributes = True



class PutMovieCastId(BaseModel):
    id: str = Field(..., max_length=100)
    movie_id: Optional[Union[int, float]]=None
    actor_name: Optional[str]=None
    character_name: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMovies(BaseModel):
    title: str = Field(..., max_length=255)
    synopsis: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    poster_url: Optional[str]=None
    trailer_url: Optional[str]=None
    language: Optional[str]=None
    release_date_dt: Optional[str]=None
    rating: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMoviesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    synopsis: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    poster_url: Optional[str]=None
    trailer_url: Optional[str]=None
    language: Optional[str]=None
    release_date_dt: Optional[str]=None
    rating: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShowtimes(BaseModel):
    movie_id: Optional[Union[int, float]]=None
    theater_id: Optional[Union[int, float]]=None
    hall_name: Optional[str]=None
    start_time_dt: str = Field(..., max_length=100)
    format: Optional[str]=None
    total_seats: Optional[Union[int, float]]=None
    available_seats: Optional[Union[int, float]]=None
    base_price: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShowtimesId(BaseModel):
    id: str = Field(..., max_length=100)
    movie_id: Optional[Union[int, float]]=None
    theater_id: Optional[Union[int, float]]=None
    hall_name: Optional[str]=None
    start_time_dt: str = Field(..., max_length=100)
    format: Optional[str]=None
    total_seats: Optional[Union[int, float]]=None
    available_seats: Optional[Union[int, float]]=None
    base_price: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMovieGenresId(BaseModel):
    id: str = Field(..., max_length=100)
    movie_id: Optional[Union[int, float]]=None
    genre_name: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMovieGenresIdQueryParams(BaseModel):
    """Query parameter validation for get_movie_genres_id"""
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


class GetTheatersIdQueryParams(BaseModel):
    """Query parameter validation for get_theaters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTheatersIdQueryParams(BaseModel):
    """Query parameter validation for delete_theaters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMovieCastIdQueryParams(BaseModel):
    """Query parameter validation for get_movie_cast_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMoviesIdQueryParams(BaseModel):
    """Query parameter validation for get_movies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMoviesIdQueryParams(BaseModel):
    """Query parameter validation for delete_movies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShowtimesIdQueryParams(BaseModel):
    """Query parameter validation for get_showtimes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShowtimesIdQueryParams(BaseModel):
    """Query parameter validation for delete_showtimes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMovieCastIdQueryParams(BaseModel):
    """Query parameter validation for delete_movie_cast_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMovieGenresIdQueryParams(BaseModel):
    """Query parameter validation for delete_movie_genres_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
