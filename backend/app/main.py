import os
from datetime import timedelta

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from mysql.connector import IntegrityError

from .db import get_connection, rows
from .models import (
    AdminLoginRequest,
    CreateIdeaRequest,
    LoginRequest,
    RegisterUser,
    VerifyUserRequest,
)


app = FastAPI(title="Travel Circle API")

origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def refresh_expired_ideas(cursor):
    cursor.execute(
        """
        UPDATE travel_ideas
        SET status = 'inactive'
        WHERE status = 'active'
          AND expires_at <= NOW()
        """
    )


def user_projection(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "role": row["role"],
        "photo_url": row["photo_url"],
        "identity_document_url": row["identity_document_url"],
        "verification_status": row["verification_status"],
        "verified_by_admin_id": row["verified_by_admin_id"],
        "verified_at": row["verified_at"],
        "rejection_reason": row["rejection_reason"],
        "created_at": row["created_at"],
    }


@app.get("/health")
def health():
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT 1 AS ok")
        return rows(cursor)[0]


@app.post("/users/register", status_code=201)
def register_user(payload: RegisterUser):
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                INSERT INTO users (
                  name,
                  email,
                  password_hash,
                  role,
                  photo_url,
                  identity_document_url,
                  verification_status
                )
                VALUES (%s, %s, SHA2(%s, 256), 'user', %s, %s, 'pending')
                """,
                (
                    payload.name,
                    payload.email,
                    payload.password,
                    payload.photo_url,
                    payload.identity_document_url,
                ),
            )
        except IntegrityError as exc:
            if exc.errno == 1062:
                raise HTTPException(status_code=409, detail="Email already registered") from exc
            raise

        return {
            "id": cursor.lastrowid,
            "email": payload.email,
            "verification_status": "pending",
        }


@app.post("/auth/login")
def login(payload: LoginRequest):
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT *
            FROM users
            WHERE email = %s
              AND password_hash = SHA2(%s, 256)
              AND role = 'user'
            """,
            (payload.email, payload.password),
        )
        user = cursor.fetchone()
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        if user["verification_status"] != "approved":
            raise HTTPException(status_code=403, detail="User is not approved yet")
        return user_projection(user)


@app.post("/admin/login")
def admin_login(payload: AdminLoginRequest):
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT *
            FROM users
            WHERE email = %s
              AND password_hash = SHA2(%s, 256)
              AND role = 'admin'
            """,
            (payload.username, payload.password),
        )
        user = cursor.fetchone()
        if not user:
            raise HTTPException(status_code=401, detail="Invalid admin username or password")
        return user_projection(user)


@app.get("/admin/users")
def admin_users():
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT *
            FROM users
            WHERE role = 'user'
            ORDER BY FIELD(verification_status, 'pending', 'approved', 'rejected'), created_at DESC
            """
        )
        return [user_projection(row) for row in rows(cursor)]


@app.get("/admin/ideas")
def admin_ideas():
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        refresh_expired_ideas(cursor)
        cursor.execute(
            """
            SELECT
              travel_ideas.*,
              users.name AS user_name,
              users.email AS user_email,
              users.verification_status AS user_verification_status
            FROM travel_ideas
            JOIN users ON users.id = travel_ideas.user_id
            ORDER BY travel_ideas.created_at DESC
            """
        )
        return rows(cursor)


@app.post("/admin/users/{user_id}/verify")
def verify_user(user_id: int, payload: VerifyUserRequest):
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id
            FROM users
            WHERE id = %s
              AND role = 'admin'
            """,
            (payload.admin_id,),
        )
        if not cursor.fetchone():
            raise HTTPException(status_code=403, detail="Admin user not found")

        cursor.execute(
            """
            UPDATE users
            SET verification_status = %s,
                verified_by_admin_id = %s,
                verified_at = NOW(),
                rejection_reason = %s
            WHERE id = %s
              AND role = 'user'
            """,
            (
                payload.action,
                payload.admin_id,
                payload.note if payload.action == "rejected" else None,
                user_id,
            ),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")

        cursor.execute(
            """
            INSERT INTO verification_audit_logs (user_id, admin_id, action, note)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, payload.admin_id, payload.action, payload.note),
        )
        return {"user_id": user_id, "verification_status": payload.action}


@app.post("/ideas", status_code=201)
def create_idea(payload: CreateIdeaRequest):
    expires_at = payload.start_time + timedelta(minutes=payload.duration_minutes)
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id
            FROM users
            WHERE id = %s
              AND role = 'user'
              AND verification_status = 'approved'
            """,
            (payload.user_id,),
        )
        if not cursor.fetchone():
            raise HTTPException(status_code=403, detail="Only approved users can create ideas")

        cursor.execute(
            """
            INSERT INTO travel_ideas (
              user_id,
              city,
              activity,
              start_time,
              duration_minutes,
              expires_at,
              status
            )
            VALUES (%s, %s, %s, %s, %s, %s, 'active')
            """,
            (
                payload.user_id,
                payload.city,
                payload.activity,
                payload.start_time,
                payload.duration_minutes,
                expires_at,
            ),
        )
        idea_id = cursor.lastrowid
        create_matches(cursor, idea_id)
        return {"id": idea_id, "status": "active", "expires_at": expires_at}


@app.get("/users/{user_id}/ideas")
def user_ideas(user_id: int):
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        refresh_expired_ideas(cursor)
        cursor.execute(
            """
            SELECT *
            FROM travel_ideas
            WHERE user_id = %s
            ORDER BY start_time DESC
            """,
            (user_id,),
        )
        return rows(cursor)


@app.get("/users/{user_id}/matches")
def user_matches(user_id: int):
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        refresh_expired_ideas(cursor)
        cursor.execute(
            """
            SELECT
              matches.id,
              other_user.email AS matched_email,
              own_idea.city,
              own_idea.activity,
              own_idea.start_time,
              own_idea.duration_minutes
            FROM matches
            JOIN travel_ideas own_idea
              ON own_idea.id = CASE
                WHEN matches.user_a_id = %s THEN matches.travel_idea_a_id
                ELSE matches.travel_idea_b_id
              END
            JOIN travel_ideas other_idea
              ON other_idea.id = CASE
                WHEN matches.user_a_id = %s THEN matches.travel_idea_b_id
                ELSE matches.travel_idea_a_id
              END
            JOIN users other_user
              ON other_user.id = CASE
                WHEN matches.user_a_id = %s THEN matches.user_b_id
                ELSE matches.user_a_id
              END
            WHERE (matches.user_a_id = %s OR matches.user_b_id = %s)
              AND own_idea.status = 'active'
              AND other_idea.status = 'active'
              AND own_idea.expires_at > NOW()
              AND other_idea.expires_at > NOW()
            ORDER BY matches.created_at DESC
            """,
            (user_id, user_id, user_id, user_id, user_id),
        )
        return rows(cursor)


def create_matches(cursor, idea_id):
    cursor.execute(
        """
        INSERT IGNORE INTO matches (
          user_a_id,
          user_b_id,
          travel_idea_a_id,
          travel_idea_b_id
        )
        SELECT
          new_idea.user_id,
          other_idea.user_id,
          new_idea.id,
          other_idea.id
        FROM travel_ideas new_idea
        JOIN travel_ideas other_idea
          ON other_idea.id <> new_idea.id
         AND other_idea.user_id <> new_idea.user_id
         AND LOWER(other_idea.city) = LOWER(new_idea.city)
         AND LOWER(other_idea.activity) = LOWER(new_idea.activity)
         AND other_idea.status = 'active'
         AND other_idea.expires_at > NOW()
         AND new_idea.start_time < other_idea.expires_at
         AND other_idea.start_time < new_idea.expires_at
        JOIN users other_user
          ON other_user.id = other_idea.user_id
         AND other_user.verification_status = 'approved'
        WHERE new_idea.id = %s
          AND new_idea.status = 'active'
          AND new_idea.expires_at > NOW()
          AND NOT EXISTS (
            SELECT 1
            FROM matches
            WHERE (
              travel_idea_a_id = new_idea.id
              AND travel_idea_b_id = other_idea.id
            )
            OR (
              travel_idea_a_id = other_idea.id
              AND travel_idea_b_id = new_idea.id
            )
          )
        """,
        (idea_id,),
    )
