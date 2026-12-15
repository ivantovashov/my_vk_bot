from peewee import SqliteDatabase

DB_PATH = "bot_data.db"

db = SqliteDatabase(DB_PATH, pragmas={"foreign_keys": 1})