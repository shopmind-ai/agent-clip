import psycopg2
from config import DATABASE_URL, CLIPS_OUTPUT_DIR
import os

_DDL = """
CREATE TABLE IF NOT EXISTS clip_jobs (
    id            SERIAL PRIMARY KEY,
    job_id        VARCHAR(36)  UNIQUE NOT NULL DEFAULT gen_random_uuid()::text,
    video_url     TEXT         NOT NULL,
    status        VARCHAR(20)  NOT NULL DEFAULT 'completed',
    total_duration FLOAT,
    clip_count    INTEGER      DEFAULT 0,
    input_tokens  INTEGER      DEFAULT 0,
    output_tokens INTEGER      DEFAULT 0,
    created_at    TIMESTAMPTZ  DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS video_clips (
    id                SERIAL PRIMARY KEY,
    clip_id           VARCHAR(36) UNIQUE NOT NULL DEFAULT gen_random_uuid()::text,
    job_id            VARCHAR(36) NOT NULL REFERENCES clip_jobs(job_id),
    start_time        FLOAT       NOT NULL,
    end_time          FLOAT       NOT NULL,
    title             TEXT,
    description       TEXT,
    transcript_excerpt TEXT,
    file_path         TEXT,
    created_at        TIMESTAMPTZ DEFAULT NOW()
);
"""


def check_and_init():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not set.")
    os.makedirs(CLIPS_OUTPUT_DIR, exist_ok=True)
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute(_DDL)
        conn.commit()
        print("[startup] agent-clip DB initialized.")
    finally:
        conn.close()


def save_job(job_id: str, video_url: str, total_duration: float,
             clip_count: int, usage: dict):
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO clip_jobs (job_id, video_url, total_duration, clip_count, "
                "input_tokens, output_tokens) VALUES (%s,%s,%s,%s,%s,%s) "
                "ON CONFLICT (job_id) DO NOTHING",
                (job_id, video_url, total_duration, clip_count,
                 usage.get("input_tokens", 0), usage.get("output_tokens", 0))
            )
        conn.commit()
    finally:
        conn.close()


def save_clips(clips: list[dict]):
    if not clips:
        return
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            for clip in clips:
                cur.execute(
                    "INSERT INTO video_clips "
                    "(clip_id, job_id, start_time, end_time, title, description, "
                    "transcript_excerpt, file_path) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (clip_id) DO NOTHING",
                    (clip["clip_id"], clip["job_id"], clip["start_time"], clip["end_time"],
                     clip.get("title"), clip.get("description"),
                     clip.get("transcript_excerpt"), clip.get("file_path"))
                )
        conn.commit()
    finally:
        conn.close()
