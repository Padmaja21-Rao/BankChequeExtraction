import psycopg2
import os
import logging
from urllib.parse import urlparse
from dotenv import load_dotenv  # <-- load .env support

# Load environment variables from .env file
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)

# Set up the connection
def get_db_connection():
    try:
        DATABASE_URL = os.getenv("DATABASE_URL")

        if not DATABASE_URL:
            raise ValueError("DATABASE_URL is not set in the environment.")

        parsed_url = urlparse(DATABASE_URL)

        db_host = parsed_url.hostname
        db_port = parsed_url.port or 5432
        db_user = parsed_url.username
        db_password = parsed_url.password
        db_name = parsed_url.path.lstrip("/")

        return psycopg2.connect(
            host=db_host,
            port=db_port,
            user=db_user,
            password=db_password,
            dbname=db_name
        )
    except Exception as error:
        logging.error(f"Error connecting to the database: {error}")
        raise


def insert_cheque_details(details):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        insert_query = """
        INSERT INTO cheque_details (
            payee_name, cheque_date, cheque_number, account_number, 
            bank_name, branch, amount_in_words, amount_in_numbers, 
            signature_name, micr_code, ifsc_code
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        data = (
            details.get("payeeName", ""),
            details.get("date", ""),
            details.get("chequeNumber", ""),
            details.get("accountNumber", ""),
            details.get("bankName", ""),
            details.get("branch", ""),
            details.get("amountInWords", ""),
            details.get("amountInNumbers", ""),
            details.get("signatureName", ""),
            details.get("micrCode", ""),
            details.get("ifscCode", "")
        )

        cursor.execute(insert_query, data)
        connection.commit()
        cursor.close()
        connection.close()
        logging.info("Cheque details inserted successfully.")

    except Exception as error:
        logging.error(f"Error inserting cheque details: {error}")
        raise


def fetch_cheque_details():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        select_query = "SELECT * FROM cheque_details"
        cursor.execute(select_query)

        rows = cursor.fetchall()
        logging.info(f"Fetched rows: {rows}")
        cursor.close()
        connection.close()

        if not rows:
            logging.info("No cheque details found in the database.")
        
        return rows

    except Exception as error:
        logging.error(f"Error fetching cheque details: {error}")
        return []
