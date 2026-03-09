"""App entry: setup logger and run scheduler or single pipeline."""
from app.logger import setup_logger
from app.scheduler import start_scheduler


def main() -> None:
    """Configure logging and start the hourly scheduler."""
    setup_logger()
    start_scheduler()


if __name__ == "__main__":
    main()
