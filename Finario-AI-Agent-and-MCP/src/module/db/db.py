from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import OperationalError
from psycopg2.errors import DuplicateDatabase as Psycopg2DuplicateDatabase
from src.config import DATABASE_URL, DB_NAME

# Connect to the default PostgreSQL database (e.g., 'postgres')
# to create the new database
default_engine = create_engine(
    DATABASE_URL.replace(f"/{DB_NAME}", "/postgres"), isolation_level="AUTOCOMMIT"
)


def create_db():
    try:
        with default_engine.connect() as connection:

            result = connection.execute(
                text(f"SELECT datname FROM pg_database WHERE datname = '{DB_NAME}'")
            )
            if len(result.fetchall()) == 1:
                print(
                    f"Database '{DB_NAME}' already exists. Application will continue."
                )
                return
            print(f"Creating database '{DB_NAME}'...")
            connection.execute(text(f"CREATE DATABASE {DB_NAME}"))
            print(f"Database '{DB_NAME}' created successfully.")
    except OperationalError as e:
        # Check if the original exception is Psycopg2DuplicateDatabase
        if hasattr(e, "orig") and isinstance(e.orig, Psycopg2DuplicateDatabase):
            print(f"Database '{DB_NAME}' already exists. Application will continue.")
        # Fallback check for other DBs or error variations
        elif "already exists" in str(e).lower():
            print(
                f"Database '{DB_NAME}' already exists (fallback check). "
                f"Application will continue."
            )
        else:
            # For other OperationalErrors, print the error.
            # The app might not start if this is critical.
            print(f"Error during initial database check/creation: {e}")


create_db()

# Now connect to the specific database
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
