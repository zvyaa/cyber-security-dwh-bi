import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DWH_USER"),
    password=os.getenv("DWH_PASSWORD"),
    host=os.getenv("DWH_HOST"),
    port=int(os.getenv("DWH_PORT")),
    database=os.getenv("DWH_NAME"),
)

engine = create_engine(url)

with engine.connect() as conn:
    total = conn.execute(text("SELECT COUNT(*) FROM dw.fact_vulnerability")).scalar()
    vendor = conn.execute(text("SELECT COUNT(*) FROM dw.dim_vendor")).scalar()
    print("Koneksi berhasil")
    print("Total baris fact_vulnerability:", total)
    print("Total vendor:", vendor)