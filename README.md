# Andrew's URL Shortener

A simple URL shortener backend service built with FastAPI and SQLite.

## Background

While reading the book _System Design Interview - An Insider's Guide_ by Alex Xu, in preparation for upcoming interviews, I wanted to put my system design theory into real practice.

One of the discussed cases in the book was designing a URL shortener. Feeling inspired, I challenged myself to create the service.

## Features

- **POST `/urls/`** – Shortens a provided URL (`long_url`) and returns a `short_url`.
- **GET `/{url_id}`** – Redirects a short URL to its original long URL.

> Full API documentation is available at `/docs/` when the server is running.

## Getting Started

1. Clone the repository.
2. Create a virtual environment.
3. Install dependencies.
4. Create a .env file in the project root with the following variables:
   - `BASE_URL` - This is the base URL for shortened links.
     - For local testing purposes, simple set this value to `http://localhost:8000/`
   - `DATABASE` - The name of the SQLite database file.
5. Start the server.

   ```
   uvicorn main:app --reload
   ```

   or

   ```
   fastapi dev
   ```
