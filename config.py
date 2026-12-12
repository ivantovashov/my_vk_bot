import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    token: str
    group_id: int

    @classmethod
    def load(cls) -> 'Settings':
        token = os.getenv("MY_VK_TOKEN")
        group_id = os.getenv("GROUP_ID")

        if not token or not group_id:
            raise RuntimeError("проверьте .env файл, в нем должен быть токен бота и group_id для корректной работы")

        return cls(
            token=token,
            group_id=int(group_id)
        )

settings = Settings.load()