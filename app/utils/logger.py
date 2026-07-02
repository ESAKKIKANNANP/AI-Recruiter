import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("ai_recruiter")

def get_logger(name: str):
    return logging.getLogger(name)
