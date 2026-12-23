from pydantic import Field, ValidationError, BaseModel

class DTO(BaseModel):
    endpoint : str = Field(min_length=8, max_length=13)
    data : str | None
    query : str | None



    