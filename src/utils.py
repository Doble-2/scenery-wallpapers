import logging
from rich.logging import RichHandler
from rich.console import Console

console = Console()

def setup_logging(verbose: bool = False):
    """Configures the logging system with Rich."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True, console=console, markup=True)]
    )

def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
