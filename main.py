from fastapi import FastAPI, Response
from scraper import estrai_tutte_le_pagine, to_csv

app = FastAPI(title="Pippo Aziende Scraper")

@app.get("/api/como/41")
def get_aziende_como_41():
    aziende = estrai_tutte_le_pagine()
    csv_data = to_csv(aziende)
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="aziende_como_41.csv"'}
    )
