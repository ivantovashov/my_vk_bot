from datetime import datetime
from peewee import (
    Model, IntegerField, TextField, ForeignKeyField, DateTimeField,
)
from bot.db.connection import db


class BaseModel(Model):
    class Meta:
        database = db


class User(BaseModel):
    user_id = IntegerField(primary_key=True)
    created_at = DateTimeField(default=datetime.now)


class Category(BaseModel):
    user = ForeignKeyField(User, backref="categories", on_delete="CASCADE")
    name = TextField()
    slug = TextField()

    class Meta:
        indexes = ((("user", "slug"), True),)  


class Expense(BaseModel):
    user = ForeignKeyField(User, backref="expenses", on_delete="CASCADE")
    category = ForeignKeyField(Category, backref="expenses", on_delete="CASCADE")
    amount = IntegerField()
    created_at = DateTimeField(default=datetime.now)

    class Meta:
        indexes = ((("user", "created_at"), False),)