from astrapy import DataAPIClient
from dotenv import load_dotenv
import streamlit as st
import os

load_dotenv(dotenv_path="./config/.env")

DB_APPLICATION_TOKEN = os.getenv("ASTRA_DB_APPLICATION_TOKEN")

@st.cache_resource
def get_db():
    client = DataAPIClient(DB_APPLICATION_TOKEN)
    db = client.get_database_by_api_endpoint("https://2d39fde3-0ccb-4d8d-94e4-43492d5f668e-us-east-2.apps.astra.datastax.com")

    return db

db = get_db()
collection_names = ["personal_data", "notes"]

for collection in collection_names:
    try:
        db.create_collection(collection)
    except:
        pass

personal_data_collection = db.get_collection("personal_data")
notes_collection = db.get_collection("notes")