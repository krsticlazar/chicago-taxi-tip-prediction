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

## Pregled bez pokretanja

Izveštaj je sveska [`chicago_taxi_tip_prediction.ipynb`](chicago_taxi_tip_prediction.ipynb). Sačuvana je sa svim tabelama i grafikonima, pa može da se čita direktno na GitHub-u.

## Uputstvo za pokretanje

Potrebni su Git i Python 3.13. Komande su za PowerShell na Windows-u.

1. Preuzeti projekat i ući u njegov folder:

   ```powershell
   git clone https://github.com/krsticlazar/chicago-taxi-tip-prediction.git
   cd chicago-taxi-tip-prediction
   ```

2. Preuzeti skup podataka [Taxi Trips Chicago 2024](https://www.kaggle.com/datasets/adelanseur/taxi-trips-chicago-2024) sa Kaggle-a, raspakovati ga i CSV fajl staviti u folder `data`. Putanja treba da bude `data/Taxi_Trips_-_2024_20240408.csv`. Podaci nisu u repozitorijumu zbog veličine (oko 340 MB). Kolone su opisane u [data/data.md](data/data.md).

3. Napraviti okruženje i instalirati pakete:

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Otvoriti svesku:

   ```powershell
   .\.venv\Scripts\python.exe -m jupyter lab chicago_taxi_tip_prediction.ipynb
   ```

   Može i u VS Code-u sa ekstenzijama Python i Jupyter. Tada za kernel treba izabrati `.venv`.

5. Pokrenuti sve ćelije redom (**Run > Run All Cells**).

Cela sveska se izvršava oko 55 minuta na laptopu sa 32 logička jezgra i 31 GB memorije. Najduže traje obučavanje stacking modela. Rezultati su ponovljivi jer je seme fiksno, a verzije paketa su zadate u `requirements.txt`. Vremena obučavanja zavise od računara.

Engleska verzija sveske je [`en/chicago_taxi_tip_prediction_en.ipynb`](en/chicago_taxi_tip_prediction_en.ipynb).
