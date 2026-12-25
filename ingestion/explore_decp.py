
import requests
import json

BASE_URL = (
    "https://data.economie.gouv.fr/api/explore/v2.1/"
    "catalog/datasets/decp-2022-marches-valides/records"
)

def explore_decp():
    params = {"limit": 5}

    print("Connexion à l'API DECP...")

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    print("\n========== DECP EXPLORATION ==========")
    print(f"Nombre total d'enregistrements : {data.get('total_count')}")

    records = data.get("results", [])

    if not records:
        print("Aucun enregistrement reçu.")
        return

    print(f"\nNombre d'exemples récupérés : {len(records)}")

    print("\nCHAMPS DISPONIBLES :")
    for field in records[0].keys():
        print(f"- {field}")

    print("\nPREMIER ENREGISTREMENT :")
    print(json.dumps(records[0], indent=4, ensure_ascii=False))

if __name__ == "__main__":
    explore_decp()
