"""Exercise Alembic and tenant boundaries on a fresh local CI database only."""

import os
from subprocess import run
from sys import executable

import psycopg
from sqlalchemy.engine import make_url


def main():
    url = make_url(os.environ["DATABASE_URL"])
    if url.host != "127.0.0.1" or url.database != "foregrid_ci":
        raise RuntimeError("Requires a disposable local foregrid_ci database")
    dsn = url.set(drivername="postgresql").render_as_string(hide_password=False)
    with psycopg.connect(dsn) as db:
        # Stand-ins for Supabase-managed roles and bucket metadata only.
        db.execute("CREATE ROLE anon NOLOGIN")
        db.execute("CREATE ROLE authenticated NOLOGIN")
        db.execute("CREATE SCHEMA storage")
        db.execute("""
            CREATE TABLE storage.buckets (
                id text PRIMARY KEY, name text, public boolean,
                file_size_limit bigint, allowed_mime_types text[]
            )
        """)

    run([executable, "-m", "alembic", "upgrade", "head"], check=True)
    with psycopg.connect(dsn) as db:
        assert db.execute(
            "SELECT public FROM storage.buckets WHERE id = 'foregrid-private'"
        ).fetchall() == [(False,)]
        for company in ("east", "west"):
            db.execute("""
                INSERT INTO organizations (id, name, slug, api_key_hash, api_key_prefix, plan, created_at)
                VALUES (%s, %s, %s, %s, 'demo', 'test', now())
            """, (company,) * 4)
            db.execute("""
                INSERT INTO datasets (id, organization_id, name, status, created_at, updated_at)
                VALUES (%s, %s, 'Daily units', 'ready', now(), now())
            """, (company, company))

        db.execute("SET LOCAL ROLE foregrid_app")
        assert db.execute("SELECT id FROM datasets").fetchall() == []
        for company in ("east", "west"):
            db.execute("SELECT set_config('app.current_organization_id', %s, true)", (company,))
            assert db.execute("SELECT id FROM datasets").fetchall() == [(company,)]
            assert db.execute("UPDATE datasets SET name = 'Updated' RETURNING id").fetchall() == [(company,)]
        db.rollback()
    print("Verified migrations, private bucket metadata and tenant-scoped reads and updates.")


if __name__ == "__main__":
    main()
