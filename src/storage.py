import json
import uuid
import os

from pathlib import Path
from datetime import datetime


# ==========================================
# PATHS AND DEFAULT DATABASE
# ==========================================

DATA_FILE = Path("data/plantguard_data.json")

PHOTO_DIR = Path("data/treatment_photos")

DEFAULT = {
    "plants": [],
    "scans": [],
    "treatments": [],
    "recovery_logs": [],
    "reminders": [],
    "advisories": [],
    "expert_requests": []
}


# ==========================================
# LOAD DATABASE
# ==========================================

def load_data():

    DATA_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not DATA_FILE.exists():

        save_data(DEFAULT.copy())

        return DEFAULT.copy()

    try:

        data = json.loads(
            DATA_FILE.read_text(
                encoding="utf-8"
            )
        )

        if not isinstance(data, dict):
            raise ValueError("Invalid database format")

        # Existing records preserve rahenge.
        for key, value in DEFAULT.items():

            if key not in data:
                data[key] = value.copy()

        return data

    except Exception as e:

        print("Database loading error:", e)

        return DEFAULT.copy()


# ==========================================
# SAVE DATABASE
# ==========================================

def save_data(data):

    DATA_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_file = DATA_FILE.with_suffix(".tmp")

    try:

        temp_file.write_text(
            json.dumps(
                data,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        os.replace(
            temp_file,
            DATA_FILE
        )

    except Exception:

        if temp_file.exists():
            temp_file.unlink()

        raise


# ==========================================
# ADD RECORD
# ==========================================

def add_record(collection, record):

    data = load_data()

    if collection not in data:
        data[collection] = []

    record = record.copy()

    record["id"] = str(uuid.uuid4())[:8]

    record["created_at"] = record.get(
        "created_at",
        datetime.now().isoformat(timespec="seconds")
    )

    data[collection].append(record)

    save_data(data)

    return record


# ==========================================
# UPDATE RECORD
# ==========================================

def update_record(collection, record_id, updates):

    data = load_data()

    records = data.get(collection, [])

    for record in records:

        if record.get("id") == record_id:

            record.update(updates)

            save_data(data)

            return True

    return False


# ==========================================
# DELETE RECORD
# ==========================================

def delete_record(collection, record_id):

    data = load_data()

    records = data.get(collection, [])

    updated_records = [
        record
        for record in records
        if record.get("id") != record_id
    ]

    if len(updated_records) == len(records):
        return False

    data[collection] = updated_records

    save_data(data)

    return True


# ==========================================
# SAVE TREATMENT / RECOVERY PHOTO
# ==========================================

def save_treatment_photo(raw, original_name="plant_photo.jpg"):

    PHOTO_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    extension = Path(original_name).suffix.lower()

    allowed_extensions = [
        ".jpg",
        ".jpeg",
        ".png"
    ]

    if extension not in allowed_extensions:
        extension = ".jpg"

    filename = (
        f"{uuid.uuid4().hex}"
        f"{extension}"
    )

    photo_path = PHOTO_DIR / filename

    photo_path.write_bytes(raw)

    return str(photo_path)


# ==========================================
# BACKUP DATABASE
# ==========================================

def backup_json(data):

    return json.dumps(
        data,
        indent=4,
        ensure_ascii=False
    ).encode("utf-8")


# ==========================================
# RESTORE DATABASE
# ==========================================

def restore_json(raw):

    data = json.loads(
        raw.decode("utf-8")
    )

    if not isinstance(data, dict):
        raise ValueError("Invalid backup file")

    for key in DEFAULT:

        if key not in data:
            data[key] = []

        if not isinstance(data[key], list):
            raise ValueError(
                f"Invalid data in collection: {key}"
            )

    return data