from pydantic import Field, ValidationError, BaseModel

class URLParts(BaseModel):
    first_part : str = Field(min_length=8, max_length=13)
    second_part : str | None
    third_part : str | None