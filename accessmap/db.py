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

def add_rule(project_id, version, role, resource_id, expected, oracle_json="{}", db_path="accessmap.db"):
    if not expected.lower() in ("allow", "deny", "na"):
        raise ValueError
    db = accessmapdb(db_path)
    cur = db.execute("INSERT INTO policy_rules(project_id, version, role, resource_id, expected, oracle_json) VALUES (?, ?, ?, ?, ?, ?)", (project_id, version, role, resource_id, expected.lower(), oracle_json, ))
    new_r = cur.lastrowid
    db.commit()
    db.close()
    return new_r

def list_rules(project_id, version=None, db_path="accessmap.db"):
    db = accessmapdb(db_path)
    if version:
        fetch = db.execute("SELECT policy_rules.*, resources.path, resources.method FROM policy_rules JOIN resources ON policy_rules.resource_id = resources.id WHERE policy_rules.project_id = ? AND policy_rules.version = ? ", (project_id, version)).fetchall()
    else:
        fetch = db.execute("SELECT policy_rules.*, resources.path, resources.method FROM policy_rules JOIN resources ON policy_rules.resource_id = resources.id WHERE policy_rules.project_id = ?", (project_id, )).fetchall()
    db.commit()
    db.close()
    return fetch


def start_run(project_id, policy_version, db_path="accessmap.db"):
    db = accessmapdb(db_path)
    cur = db.execute("INSERT INTO test_runs(project_id, policy_version, started_at, status) VALUES (?, ?, ? , ?)", (project_id, policy_version, datetime.now(timezone.utc).isoformat(), "running", ))
    r = cur.lastrowid
    db.commit()
    db.close()
    return r


def finish_run(run_id, status="done", db_path="accessmap.db"):
    db = accessmapdb(db_path)
    db.execute("UPDATE test_runs SET status = ? WHERE id = ?", (status, run_id, ))
    db.commit()
    db.close()
    return

def add_result(run_id, rule_id, result_state, status_code, reason, db_path="accessmap.db"):
    if result_state.upper() not in ("PASS", "FAIL", "ERROR", "SKIP", "INCONCLUSIVE"):
        raise ValueError
    db = accessmapdb(db_path)
    cur = db.execute("INSERT INTO test_results (run_id, rule_id, result_state, status_code, reason) VALUES (?, ?, ?, ?, ?)", (run_id, rule_id, result_state.upper(), status_code, reason, ))
    r = cur.lastrowid
    db.commit()
    db.close()
    return r

def list_results(run_id, db_path="accessmap.db"):
    db = accessmapdb(db_path)
    fetch = db.execute("SELECT test_results.* , policy_rules.role, policy_rules.expected, resources.method, resources.path FROM test_results JOIN Policy_rules ON test_results.rule_id = policy_rules.id JOIN resources ON policy_rules.resource_id = resources.id WHERE test_results.run_id = ?", (run_id, )).fetchall()
    db.commit()
    db.close()
    return fetch


    

