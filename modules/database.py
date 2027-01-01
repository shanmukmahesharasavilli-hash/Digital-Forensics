
import sqlite3
import uuid

from datetime import datetime, timezone


DATABASE_NAME = "evidence_database.db"


def get_connection():

    connection = sqlite3.connect(DATABASE_NAME)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    # Evidence Records

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidence_records (

            evidence_id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            file_hash TEXT NOT NULL,
            file_size TEXT,
            registration_time TEXT

        )
    """)

    # Custody Events

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS custody_events (

            event_id TEXT PRIMARY KEY,
            evidence_id TEXT NOT NULL,
            person TEXT NOT NULL,
            action TEXT NOT NULL,
            remarks TEXT,
            timestamp TEXT NOT NULL,

            FOREIGN KEY (evidence_id)
            REFERENCES evidence_records(evidence_id)

        )
    """)

    # Investigation Cases

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS investigation_cases (

            case_id TEXT PRIMARY KEY,
            case_title TEXT NOT NULL,
            description TEXT,
            investigator TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL

        )
    """)

    # Case and Evidence Relationship

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS case_evidence (

            case_id TEXT NOT NULL,
            evidence_id TEXT NOT NULL,
            linked_at TEXT NOT NULL,

            PRIMARY KEY (case_id, evidence_id),

            FOREIGN KEY (case_id)
            REFERENCES investigation_cases(case_id),

            FOREIGN KEY (evidence_id)
            REFERENCES evidence_records(evidence_id)

        )
    """)

    connection.commit()

    connection.close()


# Evidence Record Functions


def save_evidence_record(record):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO evidence_records
        VALUES (?, ?, ?, ?, ?)
    """, (
        record["Evidence ID"],
        record["Filename"],
        record["SHA-256 Hash"],
        record["File Size"],
        record["Registration Time (UTC)"]
    ))

    connection.commit()

    connection.close()


def get_evidence_by_hash(file_hash):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM evidence_records
        WHERE file_hash = ?
        ORDER BY registration_time
        LIMIT 1
    """, (file_hash,))

    record = cursor.fetchone()

    connection.close()

    if record is None:
        return None

    return dict(record)


def get_evidence_record(evidence_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM evidence_records
        WHERE evidence_id = ?
    """, (evidence_id,))

    record = cursor.fetchone()

    connection.close()

    if record is None:
        return None

    return dict(record)


# Chain of Custody Functions


def save_custody_event(evidence_id, event):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO custody_events
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        event["Event ID"],
        evidence_id,
        event["Person"],
        event["Action"],
        event["Remarks"],
        event["Timestamp (UTC)"]
    ))

    connection.commit()

    connection.close()


def get_custody_history(evidence_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM custody_events
        WHERE evidence_id = ?
        ORDER BY timestamp, rowid
    """, (evidence_id,))

    events = [
        dict(row)
        for row in cursor.fetchall()
    ]

    connection.close()

    return events


# Investigation Case Functions


def create_investigation_case(
    case_title,
    description,
    investigator
):

    case_id = str(uuid.uuid4())

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO investigation_cases
        (
            case_id,
            case_title,
            description,
            investigator,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        case_id,
        case_title,
        description,
        investigator,
        "Open",
        created_at
    ))

    connection.commit()

    connection.close()

    return case_id


def get_all_cases():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM investigation_cases
        ORDER BY created_at DESC
    """)

    cases = [
        dict(row)
        for row in cursor.fetchall()
    ]

    connection.close()

    return cases


def get_case(case_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM investigation_cases
        WHERE case_id = ?
    """, (case_id,))

    case = cursor.fetchone()

    connection.close()

    if case is None:
        return None

    return dict(case)


def link_evidence_to_case(case_id, evidence_id):

    connection = get_connection()

    cursor = connection.cursor()

    linked_at = datetime.now(
        timezone.utc
    ).isoformat()

    cursor.execute("""
        INSERT OR IGNORE INTO case_evidence
        (
            case_id,
            evidence_id,
            linked_at
        )
        VALUES (?, ?, ?)
    """, (
        case_id,
        evidence_id,
        linked_at
    ))

    connection.commit()

    connection.close()


def get_case_evidence(case_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            evidence_records.*,
            case_evidence.linked_at

        FROM case_evidence

        JOIN evidence_records
        ON case_evidence.evidence_id =
           evidence_records.evidence_id

        WHERE case_evidence.case_id = ?

        ORDER BY case_evidence.linked_at
    """, (case_id,))

    evidence = [
        dict(row)
        for row in cursor.fetchall()
    ]

    connection.close()

    return evidence


def update_case_status(case_id, status):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE investigation_cases
        SET status = ?
        WHERE case_id = ?
    """, (status, case_id))

    connection.commit()

    connection.close()
