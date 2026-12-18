from pydantic import BaseModel, ConfigDict, Field


class GeneratedAnswer(BaseModel):

    model_config = ConfigDict(extra="forbid")

    answer: str = Field(
        min_length=1,
        max_length=3000
    )