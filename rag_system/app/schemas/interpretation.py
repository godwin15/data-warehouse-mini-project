from typing import Literal

from pydantic import BaseModel, ConfigDict


class LLMInterpretation(BaseModel):

    model_config = ConfigDict(extra="forbid")

    operation: Literal[
        "value",
        "difference",
        "max",
        "min",
        "mean",
        "sum",
        "trend",
        "unsupported"
    ]

    @property
    def in_scope(self) -> bool:

        return self.operation != "unsupported"