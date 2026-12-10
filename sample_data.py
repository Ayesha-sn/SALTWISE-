
import pandas as pd


def get_sample_fields():
    """Return fictional field records for the SALTWISE prototype."""

    data = [
        {
            "field_id": "AD-001",
            "location": "Madinat Zayed",
            "crop": "Date Palm",
            "ece": 3.2,
            "ecw": 1.1,
            "drainage": "Good",
            "land_use": "Agricultural",
        },
        {
            "field_id": "AD-002",
            "location": "Liwa",
            "crop": "Vegetables",
            "ece": 9.4,
            "ecw": 2.8,
            "drainage": "Poor",
            "land_use": "Agricultural",
        },
        {
            "field_id": "AD-003",
            "location": "Ghayathi",
            "crop": "Date Palm",
            "ece": 5.6,
            "ecw": 1.9,
            "drainage": "Moderate",
            "land_use": "Agricultural",
        },
        {
            "field_id": "AD-004",
            "location": "Ruwais",
            "crop": "Fodder",
            "ece": 12.3,
            "ecw": 3.4,
            "drainage": "Poor",
            "land_use": "Agricultural",
        },
        {
            "field_id": "AD-005",
            "location": "Al Sila",
            "crop": "Date Palm",
            "ece": 1.5,
            "ecw": 0.8,
            "drainage": "Good",
            "land_use": "Agricultural",
        },
        {
            "field_id": "AD-006",
            "location": "Madinat Zayed",
            "crop": "Vegetables",
            "ece": 7.2,
            "ecw": 2.1,
            "drainage": "Moderate",
            "land_use": "Agricultural",
        },
        {
            "field_id": "AD-007",
            "location": "Liwa",
            "crop": "Fodder",
            "ece": 16.8,
            "ecw": 4.2,
            "drainage": "Poor",
            "land_use": "Agricultural",
        },
        {
            "field_id": "AD-008",
            "location": "Ghayathi",
            "crop": "Date Palm",
            "ece": 2.7,
            "ecw": 1.3,
            "drainage": "Good",
            "land_use": "Agricultural",
        },
    ]

    df = pd.DataFrame(data)
    df["data_type"] = "Demonstration data"

    return df
