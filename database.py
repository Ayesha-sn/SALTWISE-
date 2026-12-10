
import sqlite3
import pandas as pd

DATABASE_NAME = "saltwise.db"


def get_connection():
    """Create a connection to the SALTWISE database."""
    return sqlite3.connect(DATABASE_NAME)


def initialise_database():
    """Create the required database tables."""

    conn = get_connection()
    cursor = conn.cursor()

    # Table 1: Field information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fields (
            field_id TEXT PRIMARY KEY,
            location TEXT NOT NULL,
            crop TEXT,
            drainage TEXT,
            land_use TEXT
        )
    """)

    # Table 2: Soil assessment history
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assessments (
            assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            field_id TEXT NOT NULL,
            assessment_date TEXT NOT NULL,
            ece REAL NOT NULL,
            ecw REAL,
            FOREIGN KEY (field_id) REFERENCES fields(field_id)
        )
    """)

    conn.commit()
    conn.close()


def save_sample_fields(df):
    """Save demonstration field records to the database."""

    conn = get_connection()

    fields_df = df[
        ["field_id", "location", "crop", "drainage", "land_use"]
    ]

    fields_df.to_sql(
        "fields",
        conn,
        if_exists="replace",
        index=False
    )

    assessments_df = df[
        ["field_id", "ece", "ecw"]
    ].copy()

    assessments_df["assessment_date"] = "2026-12-10"

    assessments_df.to_sql(
        "assessments",
        conn,
        if_exists="replace",
        index=False
    )

    conn.close()


def get_all_fields():
    """Retrieve field records and their latest assessment."""

    conn = get_connection()

    query = """
        SELECT
            f.field_id,
            f.location,
            f.crop,
            f.drainage,
            f.land_use,
            a.ece,
            a.ecw,
            a.assessment_date
        FROM fields f
        LEFT JOIN assessments a
        ON f.field_id = a.field_id
    """

    df = pd.read_sql_query(query, conn)

    conn.close()

    return df
