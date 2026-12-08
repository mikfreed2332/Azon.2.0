from pydantic import BaseModel
from uuid import UUID


class CategoryResponse(BaseModel):


    id: UUID
    name: str
    slug: str
    description: str | None
    is_seed: bool