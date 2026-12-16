import tomllib
from pathlib import Path
from psycopg2.extensions import parse_dsn

path = Path(".streamlit/secrets.toml")

with open(path, "rb") as f:
    secrets = tomllib.load(f)

details = parse_dsn(secrets["DATABASE_URL"])

print("Host:", details.get("host"))
print("Port:", details.get("port"))
print("Username:", details.get("user"))
print("Database:", details.get("dbname"))
print("Password present:", bool(details.get("password")))