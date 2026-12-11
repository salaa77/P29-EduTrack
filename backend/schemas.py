
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


# Informations communes aux etudiants

class StudentBase(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    first_name: str = Field(
        min_length=2,
        max_length=50
    )

    last_name: str = Field(
        min_length=2,
        max_length=50
    )

    email: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )

    group: Literal["G1", "G2", "G3", "G4"]

    status: Literal["active", "inactive"] = "active"


# Creation d'un etudiant

class StudentCreate(StudentBase):

    student_id: str = Field(
        pattern=r"^STU[0-9]{3,}$"
    )


# Modification d'un etudiant

class StudentUpdate(StudentBase):
    pass


# Mise a jour d'une activite

class ActivityUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    progress: int = Field(ge=0, le=100)

    time_spent_minutes: int = Field(ge=0)

    attempts: int = Field(ge=0)


# Ajout ou modification d'une evaluation

class EvaluationUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    score: float = Field(ge=0, le=20)
