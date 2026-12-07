# Predviđanje napojnice za taksi vožnje u Čikagu

[English](README_en.md)

Projekat iz predmeta Mašinsko učenje. Cilj je da se proceni iznos napojnice u dolarima za taksi vožnje u Čikagu plaćene karticom, na osnovu podataka poznatih na kraju vožnje: cene, trajanja, dužine, lokacije, vremena polaska i taksi kompanije.

Zadatak je regresija na javnim podacima o taksi vožnjama u Čikagu iz 2024. Porede se pojedinačni modeli i ansambli, a ispituje se i uticaj redukcije dimenzionalnosti.

## Tehnologije

- Python 3.13
- Jupyter Notebook
- pandas, NumPy, scikit-learn, matplotlib

## Podaci

Skup podataka [Taxi Trips Chicago 2024](https://www.kaggle.com/datasets/adelanseur/taxi-trips-chicago-2024) preuzima se sa Kaggle-a. CSV fajl se smešta na putanju `data/Taxi_Trips_-_2024_20240408.csv`. Podaci nisu deo repozitorijuma.

## Pokretanje

1. U korenu repozitorijuma napraviti okruženje i instalirati pakete:

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Otvoriti `chicago_taxi_tip_prediction.ipynb` (srpski) ili `chicago_taxi_tip_prediction_en.ipynb` (engleski) u Jupyter-u ili u VS Code-u sa ekstenzijama Python i Jupyter.
3. Izabrati `.venv` kao kernel i pokrenuti sve ćelije redom (**Run All**).
