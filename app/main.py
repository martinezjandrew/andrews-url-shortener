from fastapi import FastAPI, status
from fastapi.responses import JSONResponse, RedirectResponse
from dotenv import load_dotenv
from typing import cast
import sqlite3
import uuid
import base64
import os

app = FastAPI()

#   ---
# environment set up
#   ---

load_dotenv()

BASE_URL = os.getenv("BASE_URL")
DATABASE = cast(str, os.getenv("DATABASE"))

if BASE_URL is None:
    raise RuntimeError("No BASE_URL environment variable is set.")

if DATABASE is None:
    raise RuntimeError("No DATABASE environment variabel is set.")

#   ---
#   database connection/setup
#   ---

with sqlite3.connect(DATABASE) as conn:
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS urls (id TEXT PRIMARY KEY, long_url TEXT, short_url TEXT)"
    )
    cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_long_url ON urls(long_url)")

    conn.commit()

#   ---
#   helper functions
#   ---


def generate_short_url(long_url: str) -> str:
    """
    Generate a short URL given a long URL.

    Parameters:
    - long_url (str): The original URL to shorten.

    Returns:
    - str: The shortened URL, consisting of the base URL and the URL ID.
    """

    while True:
        id = uuid.uuid4()
        short_url = base64.urlsafe_b64encode(id.bytes)[:7].decode("utf-8")

        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM urls WHERE short_url = ?", (short_url,))
            if cursor.fetchone() is None:
                cursor.execute(
                    "INSERT INTO urls (id, long_url, short_url) VALUES (?, ?, ?)",
                    (
                        str(id),
                        long_url,
                        short_url,
                    ),
                )
                conn.commit()

                return f"{BASE_URL}/{short_url}"


def get_short_url(long_url: str) -> str | None:
    """
    Queries the database for the shortened URL of a long URL, if it exists.

    Parameters:
    - long_url (str): The original URL to shorten.

    Returns:
    - str or None: The shortened URL if it exists, otherwise None.
    """

    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT short_url FROM urls WHERE long_url = ?", (long_url,))

    row = cursor.fetchone()

    return f"{BASE_URL}/{row[0]}" if row else None


def get_long_url(short_url: str) -> str | None:
    """
    Queries the database for the original URL of a shortened URL, if it exists.

    Parameters:
    - short_url (str): A shortened URL belonging to a long URL.

    Returns:
    - str or None: The original URL if it exists, otherwise None.
    """

    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT long_url FROM urls WHERE short_url = ?", (short_url,))

        row = cursor.fetchone()

    return row[0] if row else None


def validate_url(url: str) -> bool:
    """
    Determines whether the provided URL is valid by ensuring it has 'https://' at the beginning.

    Parameters:
    - url (str): A URL to validate.

    Returns:
    - bool
    """
    return url.startswith("https://")


@app.post("/urls/")
async def create_short_url(long_url: str):
    """
    Create a new, shorted URL from a provided URL

    - **long_url**: The URL that is to be shortened.
    - Returns a **short_url**, which will redirect to the original URL.
    """

    if not validate_url(long_url):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": "Invalid URL: must start with 'https://'"},
        )

    short_url = get_short_url(long_url)

    if not short_url:
        short_url = generate_short_url(long_url)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED, content={"short_url": short_url}
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK, content={"short_url": short_url}
    )


@app.get("/{url_id}")
async def redirect_to_long_url(url_id: str):
    """
    From the provided URL ID, redirects to the saved, original URL.

    - **url_id**: The URL ID which identifies the original ID to redirect to.
    """
    long_url = get_long_url(url_id)

    if long_url:
        return RedirectResponse(url=long_url)
    else:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "message": f"Invalid link: '{BASE_URL}/{url_id}' did not resolve to a saved long URL"
            },
        )
