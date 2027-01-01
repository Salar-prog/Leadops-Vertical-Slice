import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("leadops-worker")

def main():
    logger.info("LeadOps Worker Started (VS1 Scaffolding)")
    while True:
        time.sleep(10)

if __name__ == "__main__":
    main()
