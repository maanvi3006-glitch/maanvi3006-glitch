import pandas as pd


def _boolean_converter(value: str) -> bool:
    return str(value).strip().lower() == "true"


def load_students(path: str) -> pd.DataFrame:
    students = pd.read_csv(path)
    students["signup_date"] = pd.to_datetime(students["signup_date"], errors="coerce")
    students["current_level"] = pd.to_numeric(students["current_level"], errors="coerce").fillna(0).astype(int)
    return students


def load_assessments(path: str) -> pd.DataFrame:
    assessments = pd.read_csv(
        path,
        converters={
            "passed": _boolean_converter
        }
    )
    assessments["attempt_date"] = pd.to_datetime(assessments["attempt_date"], errors="coerce")
    assessments["score"] = pd.to_numeric(assessments["score"], errors="coerce").fillna(0).astype(int)
    return assessments


def load_placements(path: str) -> pd.DataFrame:
    placements = pd.read_csv(
        path,
        converters={
            "interview_cleared": _boolean_converter,
            "placed": _boolean_converter
        }
    )
    placements["package_lpa"] = pd.to_numeric(placements["package_lpa"], errors="coerce").fillna(0).astype(int)
    return placements
