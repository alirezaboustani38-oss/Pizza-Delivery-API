import uuid

from pydantic import BaseModel, ConfigDict


class SpiceBaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    price: float


class SpiceCreateSchema(SpiceBaseSchema):
    stock: int


class SpiceTestSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str


class SpiceSchema(SpiceCreateSchema):
    id: uuid.UUID


class SpiceListItemSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    price: float
