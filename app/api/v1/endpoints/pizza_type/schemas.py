import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.api.v1.endpoints.topping.schemas import ToppingBaseSchema


class PizzaTypeBaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    price: float
    description: str


class PizzaTypeCreateSchema(PizzaTypeBaseSchema):
    dough_id: uuid.UUID
    sauce_ids: list[uuid.UUID] = Field(default_factory=list)


class PizzaTypeSauceSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    sauce_id: uuid.UUID


class PizzaTypeSchema(PizzaTypeBaseSchema):
    id: uuid.UUID
    sauces: list[PizzaTypeSauceSchema] = Field(default_factory=list)

class PizzaTypeToppingQuantityBaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    quantity: int


class PizzaTypeToppingQuantityCreateSchema(PizzaTypeToppingQuantityBaseSchema):
    topping_id: uuid.UUID


class JoinedPizzaTypeQuantitySchema(PizzaTypeBaseSchema, ToppingBaseSchema):
    pass
