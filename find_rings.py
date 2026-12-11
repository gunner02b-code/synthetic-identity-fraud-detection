"""
Group applications into clusters that are linked by a shared SSN, phone,
device or street address. If app A shares a phone with B, and B shares a
device with C, then A, B and C are one cluster even though A and C share
nothing directly. That chain is how fraud rings usually show up.

Uses "union-find", a standard way to merge groups quickly.
"""
import sqlite3


def find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]   # shortcut the path as we go
        x = parent[x]
    return x


def union(parent, a, b):
    ra, rb = find(parent, a), find(parent, b)
    if ra != rb:
        parent[rb] = ra


def build_clusters(conn: sqlite3.Connection, min_size: int = 3) -> int:
    rows = conn.execute(
        "SELECT app_id, ssn, phone, device_id, street || '|' || zip FROM applications"
    ).fetchall()
    parent = {r[0]: r[0] for r in rows}
    first_seen = {}  # (link type, value) -> first app_id that used it
    for app_id, ssn, phone, device, address in rows:
        for key in (("ssn", ssn), ("phone", phone), ("device", device), ("address", address)):
            if key in first_seen:
                union(parent, first_seen[key], app_id)
            else:
                first_seen[key] = app_id

    groups = {}
    for app_id in parent:
        groups.setdefault(find(parent, app_id), []).append(app_id)

    conn.execute("DROP TABLE IF EXISTS clusters")
    conn.execute("CREATE TABLE clusters (app_id INTEGER PRIMARY KEY, cluster_id TEXT)")
    big = sorted((g for g in groups.values() if len(g) >= min_size), key=lambda g: min(g))
    for i, members in enumerate(big, start=1):
        conn.executemany("INSERT INTO clusters VALUES (?, ?)",
                         [(m, f"C{i:03d}") for m in members])
    conn.commit()
    return len(big)
