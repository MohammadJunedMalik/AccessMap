import sqlite3
from datetime import datetime, timezone


def accessmapdb(db="accessmap.db"):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(" CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY AUTOINCREMENT, name, base_origin, created_at) ")
    cur.execute(" CREATE TABLE IF NOT EXISTS identities (id INTEGER PRIMARY KEY AUTOINCREMENT, project_id, label, role)")
    cur.execute(" CREATE TABLE IF NOT EXISTS resources(id INTEGER PRIMARY KEY AUTOINCREMENT, project_id, path, method, source)")
    cur.execute(" CREATE TABLE IF NOT EXISTS policy_rules(id INTEGER PRIMARY KEY AUTOINCREMENT, project_id, version, role, resource_id, expected, oracle_json)")
    cur.execute(" CREATE TABLE IF NOT EXISTS test_runs (id INTEGER PRIMARY KEY AUTOINCREMENT, project_id, policy_version, started_at, status)")
    cur.execute(" CREATE TABLE IF NOT EXISTS test_results(id INTEGER PRIMARY KEY AUTOINCREMENT, run_id, rule_id, result_state, status_code, reason)")
    conn.commit()
    return conn

def new_pro(name, base_origin, db_path="accessmap.db"):
    db = accessmapdb(db_path)
    cur = db.execute("INSERT INTO projects(name, base_origin, created_at) VALUES (?, ?, ?)",(name, base_origin, datetime.now(timezone.utc).isoformat(), ))
    db.commit()
    new_id = cur.lastrowid
    db.close()
    return new_id


def find_pro(name = None, db_path="accessmap.db"):
    db = accessmapdb(db_path)
    if name:
        fetch = db.execute("SELECT * FROM projects WHERE name = ?", (name, )).fetchone()
        
        db.close()
        return fetch
    else:
        fetch = db.execute("SELECT * FROM projects").fetchall()
        db.close()
        return fetch


def add_id(project_id, label, role, db_path="accessmap.db"):
    db = accessmapdb(db_path)
    cur = db.execute("INSERT INTO identities(project_id, label, role) VALUES (?, ?, ?)", (project_id, label, role))
    added_id = cur.lastrowid
    db.commit()
    db.close()
    return added_id

def list_id(project_id, db_path="accessmap.db"):
    db = accessmapdb(db_path)
    fetch = db.execute("SELECT * FROM identities WHERE project_id = ?", (project_id, )).fetchall()
    db.commit()
    db.close()
    return fetch

def add_resource(project_id, path, method="GET", source="manual", db_path="accessmap.db"):
    db = accessmapdb(db_path)
    cur = db.execute("INSERT INTO resources(project_id, path, method, source) VALUES (?, ?, ?, ?)", (project_id, path, method, source, ))
    added_res = cur.lastrowid
    db.commit()
    db.close()
    return added_res

def list_resources(project_id, db_path="accessmap.db"):
    db = accessmapdb(db_path)
    fetch = db.execute("SELECT * FROM resources WHERE project_id = ?", (project_id, )).fetchall()
    db.commit()
    db.close()
    return fetch 

