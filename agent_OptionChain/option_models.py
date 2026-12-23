
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class MarketDirection(str, Enum):

    BULLISH = "BULLISH"
    SLIGHTLY_BULLISH = "SLIGHTLY BULLISH"
    RANGE_BOUND = "RANGE BOUND"
    SLIGHTLY_BEARISH = "SLIGHTLY BEARISH"
    BEARISH = "BEARISH"
    INDETERMINATE = "INDETERMINATE"


class OptionIndicator(BaseModel):
    """
    Represents one row in the indicator analysis table.
    """

    indicator: str
    value: str
    interpretation: str


class AIOptionNotes(BaseModel):
    """
    Defines the limited portion of the result generated
    by the LLM.

    Market direction and numerical values are handled
    separately by deterministic Python code.
    """

    model_config = ConfigDict(extra="forbid")

    summary: str = Field(
        min_length=1,
        max_length=320
    )

    risks: list[str] = Field(
        min_length=1,
        max_length=3
    )


class OptionAnalysisResult(BaseModel):
    """
    Complete structured analysis shared by the Option Chain
    page and the future Summary Agent.
    """

    data_mode: str = "demo"

    direction: MarketDirection

    scenario_number: int | None = None

    scenario_name: str

    indicators: list[OptionIndicator]

    summary: str

    risks: list[str]

    references: list[str]
