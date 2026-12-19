import mysql.connector
from mysql.connector import pooling
import logging
from config import Config

# Configure logger
logger = logging.getLogger(__name__)

db_pool = None

def init_db():
    """Initializes the MySQL connection pool."""
    global db_pool
    try:
        # Create a connection pool to handle multiple concurrent student/admin requests efficiently
        db_pool = mysql.connector.pooling.MySQLConnectionPool(
            pool_name="campus_pool",
            pool_size=10,
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            port=Config.DB_PORT
        )
        logger.info("MySQL connection pool initialized successfully.")
        return True
    except mysql.connector.Error as err:
        logger.error(f"Error initializing connection pool: {err}")
        db_pool = None
        return False

def get_db_connection():
    """Gets a connection from the pool, or creates a direct connection if pool fails."""
    global db_pool
    if db_pool is None:
        init_db()
        
    if db_pool:
        try:
            return db_pool.get_connection()
        except mysql.connector.Error as err:
            logger.error(f"Failed to get connection from pool: {err}")
            
    # Direct fallback connection if pool is unavailable
    try:
        return mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            port=Config.DB_PORT
        )
    except mysql.connector.Error as err:
        logger.error(f"Direct connection to MySQL failed: {err}")
        return None

def execute_query(query, params=None, commit=False):
    """
    Executes a query and returns the results.
    For SELECT queries, returns a list of dictionaries mapping column name to value.
    For INSERT/UPDATE/DELETE queries, returns the row count or last inserted ID.
    """
    conn = get_db_connection()
    if not conn:
        raise Exception("Database connection could not be established.")
        
    cursor = None
    try:
        # Using dictionary=True allows cursor to return rows as dicts (column_name: value)
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if commit:
            conn.commit()
            last_id = cursor.lastrowid
            rowcount = cursor.rowcount
            return last_id if last_id else rowcount
        else:
            return cursor.fetchall()
    except mysql.connector.Error as err:
        logger.error(f"Query execution failed: {err}\nQuery: {query}\nParams: {params}")
        if commit:
            conn.rollback()
        raise err
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def execute_transaction(queries_with_params):
    """
    Executes multiple queries within a single transaction.
    queries_with_params: list of tuples (query, params)
    """
    conn = get_db_connection()
    if not conn:
        raise Exception("Database connection could not be established.")
        
    cursor = None
    try:
        conn.start_transaction()
        cursor = conn.cursor(dictionary=True)
        results = []
        for query, params in queries_with_params:
            cursor.execute(query, params)
            results.append(cursor.lastrowid or cursor.rowcount)
        conn.commit()
        return results
    except mysql.connector.Error as err:
        logger.error(f"Transaction failed, rolling back: {err}")
        conn.rollback()
        raise err
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
