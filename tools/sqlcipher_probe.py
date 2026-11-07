"""Bounded M0 SQLCipher compatibility probe.

Run only in a disposable test directory with a candidate SQLCipher binding installed.
This is an early compatibility screen, not a complete security validation.
"""

from __future__ import annotations

import importlib.metadata
import platform
import secrets
import sys
import tempfile
from pathlib import Path


def main() -> int:
    try:
        from sqlcipher3 import dbapi2 as sqlcipher
    except ImportError as exc:
        print(f"FAIL: cannot import sqlcipher3.dbapi2: {exc}")
        return 2

    try:
        package_version = importlib.metadata.version("sqlcipher3")
    except importlib.metadata.PackageNotFoundError:
        package_version = "unknown"

    print(f"Python: {sys.version}")
    print(f"Platform: {platform.platform()}")
    print(f"Binding distribution: sqlcipher3 {package_version}")
    print(f"Module: {sqlcipher.__file__}")

    with tempfile.TemporaryDirectory(prefix="ved-ai-sqlcipher-") as temp_dir:
        database_path = Path(temp_dir) / "probe.db"
        key_hex = secrets.token_hex(32)
        key_pragma = f"PRAGMA key = \"x'{key_hex}'\""

        connection = sqlcipher.connect(str(database_path))
        try:
            connection.execute(key_pragma)
            cipher_version = connection.execute("PRAGMA cipher_version").fetchone()
            if not cipher_version or not cipher_version[0]:
                raise RuntimeError("SQLCipher cipher_version is unavailable")

            journal_mode = connection.execute("PRAGMA journal_mode=WAL").fetchone()
            if not journal_mode or journal_mode[0].lower() != "wal":
                raise RuntimeError(f"WAL mode unavailable: {journal_mode}")

            connection.execute("CREATE TABLE probe (id INTEGER PRIMARY KEY, value TEXT)")
            connection.execute("INSERT INTO probe(value) VALUES (?)", ("ved-ai-m0",))
            connection.execute("CREATE VIRTUAL TABLE probe_fts USING fts5(value)")
            connection.execute("INSERT INTO probe_fts(value) VALUES (?)", ("searchable",))
            fts_result = connection.execute(
                "SELECT value FROM probe_fts WHERE probe_fts MATCH ?", ("searchable",)
            ).fetchone()
            if fts_result != ("searchable",):
                raise RuntimeError("FTS5 query failed")

            connection.commit()
            result = connection.execute(
                "SELECT value FROM probe WHERE id = 1"
            ).fetchone()
            if result != ("ved-ai-m0",):
                raise RuntimeError("Encrypted database round-trip failed")
            connection.close()

            header = database_path.read_bytes()[:16]
            if header == b"SQLite format 3\x00":
                raise RuntimeError("Database header is plaintext SQLite")

            reopened = sqlcipher.connect(str(database_path))
            try:
                reopened.execute(key_pragma)
                reopened_value = reopened.execute(
                    "SELECT value FROM probe WHERE id = 1"
                ).fetchone()
                if reopened_value != ("ved-ai-m0",):
                    raise RuntimeError("Reopening encrypted database failed")
            finally:
                reopened.close()

            wrong_key_connection = sqlcipher.connect(str(database_path))
            try:
                wrong_key_connection.execute(
                    f"PRAGMA key = \"x'{secrets.token_hex(32)}'\""
                )
                try:
                    wrong_key_connection.execute(
                        "SELECT count(*) FROM sqlite_master"
                    ).fetchone()
                except Exception:
                    pass
                else:
                    raise RuntimeError("Database unexpectedly opened with an incorrect key")
            finally:
                wrong_key_connection.close()

            print(f"SQLCipher version: {cipher_version[0]}")
            print("FTS5 create/query: PASS")
            print("WAL mode: PASS")
            print("Encrypted create/write/reopen: PASS")
            print("Plaintext-header check: PASS")
            print("Wrong-key rejection: PASS")
            print("RESULT: M0 technical probe passed; license/provenance review remains separate.")
            return 0
        finally:
            try:
                connection.close()
            except Exception:
                pass


if __name__ == "__main__":
    raise SystemExit(main())
