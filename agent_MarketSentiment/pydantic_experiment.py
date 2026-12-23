
from pydantic import BaseModel, Field, ValidationError

#Basic trade details with value constraints.
class Trade(BaseModel):
    symbol: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    price: float = Field(gt=0)

if __name__ == "__main__":
    try:
        trade = Trade(
            symbol="NIFTY",
            quantity=-50,
            price=125.50
        )
        print(trade)

    except ValidationError as error:

        # Pydantic identifies the exact fields that failed validation, which makes debugging much easier.
        print(error)