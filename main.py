import logging
from loader import bot

def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    bot.run()

if __name__ == '__main__':
    main()