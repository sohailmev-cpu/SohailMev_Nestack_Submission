
from fastapi import APIRouter, Depends, HTTPException, status, Path

from app.database import get_connection
from app.dependencies import get_current_user
from app.schemas import CreateRecordRequest


router = APIRouter()


# --------------------------------------------------
# 1. CREATE A RECORD
# --------------------------------------------------

@router.post("/records", status_code=status.HTTP_201_CREATED)
def create_record(
    record: CreateRecordRequest,
    current_user: dict = Depends(get_current_user)
):

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO records (owner_id, title, body)
            VALUES (?, ?, ?)
            """,
            (
                current_user["user_id"],
                record.title,
                record.body
            )
        )

        record_id = cursor.lastrowid

        connection.commit()

    return {
        "message": "Record created successfully.",
        "record_id": record_id,
        "title": record.title,
        "body": record.body
    }


# --------------------------------------------------
# 2. READ A RECORD
# --------------------------------------------------

@router.get("/records/{record_id}")
def get_record(
    record_id: int = Path(ge=1),
    current_user: dict = Depends(get_current_user)
):

    with get_connection() as connection:

        record = connection.execute(
            """
            SELECT record_id, owner_id, title, body, created_at
            FROM records
            WHERE record_id = ?
            """,
            (record_id,)
        ).fetchone()

    # Check whether the record exists.
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found."
        )

    # Verify record ownership or administrator role.
    if (
        record["owner_id"] != current_user["user_id"]
        and current_user["role"] != "admin"
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found."
        )

    return {
        "record_id": record["record_id"],
        "title": record["title"],
        "body": record["body"],
        "created_at": record["created_at"]
    }
