"""Veritabanına SQL aktarım modülü."""

import subprocess
import sys


def _split_statements(sql_text):
    """SQL metnini çalıştırılabilir statement'lara böler."""
    result = []
    for s in sql_text.split(';'):
        s = s.strip()
        if s and not s.startswith('--'):
            result.append(s)
    return result


def push_to_db(sql_text, engine, conn_str, progress_cb, done_cb, error_cb):
    """SQL cümlelerini belirtilen veritabanı motoruna aktarır."""
    try:
        statements = _split_statements(sql_text)
        total = len(statements)

        def run(con, cur):
            for i, stmt in enumerate(statements):
                cur.execute(stmt)
                progress_cb(int((i + 1) / total * 100))
            con.commit()
            con.close()

        if engine == "SQLite":
            import sqlite3
            con = sqlite3.connect(conn_str)
            run(con, con.cursor())

        elif engine == "PostgreSQL":
            try:
                import psycopg2
            except ImportError:
                subprocess.check_call([
                    sys.executable, "-m", "pip", "install",
                    "psycopg2-binary", "--break-system-packages", "-q"])
                import psycopg2
            con = psycopg2.connect(conn_str)
            run(con, con.cursor())

        elif engine == "MySQL":
            try:
                import mysql.connector as mysql
            except ImportError:
                subprocess.check_call([
                    sys.executable, "-m", "pip", "install",
                    "mysql-connector-python", "--break-system-packages", "-q"])
                import mysql.connector as mysql
            params = {
                k.strip(): v.strip()
                for p in conn_str.split(';') if '=' in p
                for k, v in [p.split('=', 1)]
            }
            con = mysql.connect(**params)
            run(con, con.cursor())

        elif engine == "MSSQL":
            try:
                import pymssql
            except ImportError:
                subprocess.check_call([
                    sys.executable, "-m", "pip", "install",
                    "pymssql", "--break-system-packages", "-q"])
                import pymssql
            raw = {}
            for part in conn_str.split(';'):
                if '=' in part:
                    k, v = part.split('=', 1)
                    raw[k.strip().lower()] = v.strip()
            host = raw.get('server') or raw.get('data source') or raw.get('host', '')
            database = raw.get('database') or raw.get('initial catalog', '')
            user = raw.get('user id') or raw.get('uid') or raw.get('user', '')
            password = raw.get('password') or raw.get('pwd', '')
            port = 1433
            if ',' in host:
                host, ps = host.rsplit(',', 1)
                try:
                    port = int(ps.strip())
                except ValueError:
                    pass
            con = pymssql.connect(
                server=host, user=user, password=password,
                database=database, port=port, charset='UTF-8')
            run(con, con.cursor())

        done_cb()
    except Exception as e:
        error_cb(str(e))
