# Predviđanje napojnice za taksi vožnje u Čikagu

[English](en/README.md)

Projekat iz predmeta Mašinsko učenje. Cilj je da se proceni iznos napojnice u dolarima za taksi vožnje u Čikagu plaćene karticom, na osnovu podataka poznatih na kraju vožnje: cene, trajanja, dužine, lokacije, vremena polaska i taksi kompanije.

Zadatak je regresija na javnim podacima o taksi vožnjama u Čikagu iz 2024. Porede se pojedinačni modeli i ansambli, a ispituje se i uticaj redukcije dimenzionalnosti.

## Rezultati

Poslednja petina vožnji (od 20. februara 2024) izdvojena je kao test skup i korišćena je samo za završnu ocenu i analizu grešaka. Modeli su izabrani unakrsnom validacijom po taksijima. Metrika je srednja apsolutna greška (MAE) u dolarima.

| Model | MAE na validaciji | MAE na testu |
| --- | ---: | ---: |
| HGB sa Lasso selekcijom obeležja | 1,6466 | 1,5234 |
| Stacking (Ridge, Random Forest, HGB) | 1,6558 | 1,5329 |
| Stalan procenat cene | 2,0523 | 1,9335 |
| Medijana | 3,6208 | 3,5819 |

Razlika MAE na testu (HGB minus stacking) je -0,94 centa po vožnji, uz 95% interval poverenja od -1,18 do -0,70 centa. Negativna razlika znači da HGB ima manju grešku.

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

2. Otvoriti `chicago_taxi_tip_prediction.ipynb` (srpski) ili `en/chicago_taxi_tip_prediction_en.ipynb` (engleski) u Jupyter-u ili u VS Code-u sa ekstenzijama Python i Jupyter.
3. Izabrati `.venv` kao kernel i pokrenuti sve ćelije redom (**Run All**).

Cela sveska se izvršava oko 55 minuta na laptopu sa 32 logička jezgra i 31 GB memorije, a najduže traje obučavanje stacking modela. Slučajni postupci imaju fiksno seme, a verzije paketa su navedene u `requirements.txt`. Vremena obučavanja zavise od računara.
