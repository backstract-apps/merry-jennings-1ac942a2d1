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




class Bookings(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    showtime_id = Column(Integer, nullable=True)
    seats_selected = Column(String, nullable=True)
    ticket_type = Column(String, nullable=True)
    total_amount = Column(Float, nullable=True)
    promo_code = Column(String, nullable=True)
    payment_status = Column(String, nullable=True)
    qr_code_url = Column(String, nullable=True)
    status = Column(String, nullable=True)
    booked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MovieCast(Base):
    __tablename__ = "movie_cast"

    id = Column(Integer, primary_key=True, autoincrement=True)
    movie_id = Column(Integer, nullable=True)
    actor_name = Column(String, nullable=True)
    character_name = Column(String, nullable=True)


class MovieGenres(Base):
    __tablename__ = "movie_genres"

    id = Column(Integer, primary_key=True, autoincrement=True)
    movie_id = Column(Integer, nullable=True)
    genre_name = Column(String, nullable=True)


class Movies(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    synopsis = Column(String, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    poster_url = Column(String, nullable=True)
    trailer_url = Column(String, nullable=True)
    language = Column(String, nullable=True)
    release_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    rating = Column(String, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Showtimes(Base):
    __tablename__ = "showtimes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    movie_id = Column(Integer, nullable=True)
    theater_id = Column(Integer, nullable=True)
    hall_name = Column(String, nullable=True)
    start_time_dt = Column(DateTime, server_default=text_sql("now()"))
    format = Column(String, nullable=True)
    total_seats = Column(Integer, nullable=True)
    available_seats = Column(Integer, nullable=True)
    base_price = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Theaters(Base):
    __tablename__ = "theaters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    location = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    full_name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


