from sqlmodel import SQLModel, Field
from typing import Optional
class TableBase(SQLModel):
    id: Optional[int] = Field(default=None, primary_key=True)

