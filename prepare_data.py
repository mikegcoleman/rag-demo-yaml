"""Convert support_metadata.json into individual text files for Docker Agent RAG indexing."""
import json
import os

SRC = os.path.join(os.path.dirname(__file__), "data", "support_metadata.json")
OUT = os.path.join(os.path.dirname(__file__), "data", "tickets")

with open(SRC) as f:
    tickets = json.load(f)

os.makedirs(OUT, exist_ok=True)

for ticket_id, t in tickets.items():
    text = f"""Ticket ID: {t['ticket_id']}
Date: {t['created_at']}
OS: {t['operating_system']}
Environment: {t['environment']}
Product Version: {t['product_version']}
Subject: {t['subject']}
Resolution: {t['resolution']}
Details: {t['resolution_details']}
"""
    with open(os.path.join(OUT, f"{ticket_id}.txt"), "w") as f:
        f.write(text)

print(f"Wrote {len(tickets)} ticket files to {OUT}/")
