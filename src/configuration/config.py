from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.parent

DATA_DIR = ROOT_DIR/'data'
LOG_DIR = ROOT_DIR/'logS'
CHECKPOINT_DIR = ROOT_DIR/'checkpoint_course'

MODEL_NAME = 'google-bert/bert-base-chinese'

WEB_STATIC_DIR = ROOT_DIR/'src'/'web'/'static'

LABELS = ['B','I','O']


MYSQL_CONFIG = {
    'host':'localhost',
    'port':3306,
    'user':'root',
    'password':'hao172839',
    'db':'ai_edu',
}

NEO4J_CONFIG = {
    'uri':'neo4j://localhost:7687',
    'auth':('neo4j','hao172839')
}

