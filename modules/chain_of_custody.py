
from datetime import datetime, timezone
import uuid


def create_evidence_record(filename, file_hash, file_size):

    evidence_record = {
        "Evidence ID": str(uuid.uuid4()),
        "Filename": filename,
        "SHA-256 Hash": file_hash,
        "File Size": file_size,
        "Registration Time (UTC)": datetime.now(
            timezone.utc
        ).isoformat(),
        "Custody History": []
    }

    return evidence_record


def add_custody_event(
    evidence_record,
    person,
    action,
    remarks=""
):

    event = {
        "Event ID": str(uuid.uuid4()),
        "Person": person,
        "Action": action,
        "Remarks": remarks,
        "Timestamp (UTC)": datetime.now(
            timezone.utc
        ).isoformat()
    }

    evidence_record["Custody History"].append(event)

    return evidence_record