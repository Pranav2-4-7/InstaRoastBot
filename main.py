"""Main entry point for Project Roaster bot."""

import logging
import sys
from app.orchestrator import Orchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('roaster.log')
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Start the Project Roaster bot."""
    try:
        logger.info("=== Project Roaster Bot Starting ===")
        orchestrator = Orchestrator(config_path=".env")
        orchestrator.run()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
