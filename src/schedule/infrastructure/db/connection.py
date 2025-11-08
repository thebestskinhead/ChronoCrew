from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from .config import MYSQL_CONFIG

# 使用 MySQL 配置
DB_URL = f"mysql+pymysql://{MYSQL_CONFIG['user']}:{MYSQL_CONFIG['password']}@{MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['database']}?charset={MYSQL_CONFIG['charset']}"

engine = create_engine(
    DB_URL,
    poolclass=StaticPool,
    echo=False,
)