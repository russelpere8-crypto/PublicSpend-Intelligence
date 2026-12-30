# PublicSpend Intelligence

**Et si les données de la commande publique permettaient de mieux comprendre où va l'argent public, quels secteurs en bénéficient et comment les dépenses évoluent au fil des années ?**

Chaque année, les administrations publiques attribuent des marchés représentant des montants considérables. Derrière ces données se cachent des tendances, des concentrations de dépenses, des stratégies d'achat et des dynamiques économiques qu'il est difficile d'identifier sans un véritable travail de structuration et d'analyse.

**PublicSpend Intelligence** transforme ces données en information exploitable.

À partir des données ouvertes de la commande publique française (DECP), ce projet construit une plateforme analytique de bout en bout permettant de suivre les dépenses publiques, d'étudier les acheteurs, de comparer les catégories d'achat et d'analyser la place des fournisseurs dans les marchés publics.

L'ambition : aller au-delà du simple reporting pour construire un véritable outil d'aide à l'analyse et à la compréhension de la commande publique.

## 📊 PublicSpend Intelligence

Plateforme d'analyse de la commande publique française permettant d'explorer les dépenses publiques, les acheteurs, les fournisseurs et les catégories de marchés (CPV).

**Source des données**

Le projet s'appuie sur les **Données essentielles de la commande publique (DECP)**, qui regroupent les informations publiées sur les marchés publics français.

| Jeu de données / ressource | Accès |
|---|---|
| API DECP – Données essentielles de la commande publique | [data.gouv.fr – API DECP](https://www.data.gouv.fr/datasets/api-decp) |
| DECP – Marchés publics consolidés | [data.gouv.fr – DECP consolidées](https://www.data.gouv.fr/datasets/donnees-essentielles-de-la-commande-publique-decp-arrete-du-22-12-2022-marches) |
| DECP – Données consolidées au format tabulaire | [Téléchargement CSV / Parquet](https://www.data.gouv.fr/datasets/donnees-essentielles-de-la-commande-publique-consolidees-format-tabulaire) |
| Portail officiel des données économiques | [data.economie.gouv.fr – DECP](https://data.economie.gouv.fr/pages/donnees-essentielles-de-la-commande-publique/) |


## Executive Overview


https://github.com/user-attachments/assets/a6e62359-2f41-440d-a158-af4acbb6638d


## Market Analysis


https://github.com/user-attachments/assets/0cd627bc-f167-4fc6-b9fc-fdf4c98f8219



## Supplier Intelligence

https://github.com/user-attachments/assets/9791815a-592d-4101-9966-8433c12e0a1a

## Objectifs du projet

- Centraliser et structurer les données des marchés publics.
- Automatiser les étapes de préparation et de transformation des données.
- Contrôler la qualité et la cohérence des données.
- Construire un entrepôt de données organisé autour d'un modèle en étoile.
- Analyser les dépenses publiques, les acheteurs, les catégories CPV et les fournisseurs.
- Comparer les indicateurs entre différentes années pour identifier les évolutions et les changements de structure.
- Restituer les résultats dans un tableau de bord Power BI avec des visualisations animées grâce à Deneb.

## Architecture technique

| Couche | Technologies | Rôle |
|---|---|---|
| Source | Données ouvertes DECP | Données des marchés publics |
| Ingestion | Python | Extraction et chargement |
| Stockage | PostgreSQL 17 | Base de données analytique |
| Conteneurisation | Docker Compose | Déploiement de PostgreSQL |
| Transformation | Python, SQL, dbt | Nettoyage, structuration et agrégation |
| Modélisation | Modèle dimensionnel | Organisation en étoile |
| Qualité | Python, tests dbt | Contrôles de cohérence et d'intégrité |
| Visualisation | Power BI, Deneb, Vega | Analyse et restitution interactive |

## Pipeline de données

1. **Ingestion** : récupération des données de marchés publics.
2. **Data Quality** : analyse des valeurs manquantes, doublons et incohérences.
3. **Nettoyage** : standardisation et préparation des données avec Python.
4. **Data Warehouse** : construction du modèle dimensionnel dans PostgreSQL.
5. **Transformation analytique** : création de marts avec dbt.
6. **Business Intelligence** : exploitation des marts dans Power BI et création de visualisations interactives.

## Modélisation analytique

Le modèle de données s'appuie notamment sur :

- `fact_market` : table centrale des marchés.
- `dim_buyer` : dimension des acheteurs publics.
- `dim_supplier` : dimension des fournisseurs.
- `dim_cpv` : classification des achats selon les codes CPV.
- `dim_date` : dimension temporelle.
- `bridge_market_supplier` : relation entre marchés et titulaires.

Les principaux marts analytiques sont :

- `mart_spending_by_year`
- `mart_buyer_spending`
- `mart_cpv_spending`
- `mart_supplier_spending`

Cette organisation permet de croiser plusieurs axes d'analyse : temporel, organisationnel, sectoriel et fournisseur.

## Dashboard Power BI

Le dashboard est organisé en trois pages complémentaires.

### 01 — Executive Overview

Une vue synthétique pour comprendre rapidement les grandes tendances :

- Évolution annuelle des dépenses publiques.
- Top 10 des acheteurs publics.
- Dépenses par catégories CPV.
- Indicateurs de synthèse.

**Question métier :** quel est le volume des dépenses analysées et comment se répartit-il entre les principaux acteurs et secteurs ?

### 02 — Market Analysis

Une analyse de la structure et de la dynamique des marchés :

- Répartition des dépenses par catégorie CPV.
- Évolution du montant moyen des marchés.
- Top 10 des catégories CPV par nombre de marchés.
- Évolution du nombre de marchés par année.

**Question métier :** les dépenses évoluent-elles parce que les marchés sont plus nombreux, parce que leur montant moyen augmente, ou pour ces deux raisons ?

### 03 — Supplier Intelligence

Une analyse de la présence et du poids économique des fournisseurs :

- Top 10 des fournisseurs par dépenses attribuées.
- Répartition des dépenses par fournisseur.
- Top 10 des fournisseurs par nombre de marchés.
- Top 10 des fournisseurs par montant moyen par marché.

**Question métier :** quels fournisseurs concentrent les montants les plus importants, et lesquels remportent le plus de marchés ?

### Une dimension temporelle pour comparer les années

L'analyse ne se limite pas à observer des montants isolés. Les données temporelles permettent notamment d'étudier :

- La variation annuelle des dépenses publiques.
- L'évolution du nombre de marchés attribués.
- Les changements du montant moyen des marchés.
- Les évolutions du poids des catégories CPV dans les dépenses.

Ces comparaisons permettent de distinguer une hausse du volume de marchés d'une hausse de leur valeur moyenne, et d'identifier les changements dans la structure des achats publics.

**Visualisations animées :** plusieurs graphiques utilisent Deneb et Vega pour produire des animations en boucle directement dans Power BI.

## Résultats sur le jeu de données traité

| Indicateur | Résultat |
|---|---:|
| Marchés analysés | 1 000 |
| Dépenses globales analysées | 2 032 804 800,05 € |
| Lignes dans la mart acheteurs | 396 |
| Lignes dans la mart fournisseurs | 877 |
| Lignes dans la mart CPV | 403 |
| Lignes dans la mart annuelle | 6 |

Les montants attribués aux fournisseurs ne doivent pas être additionnés pour reconstituer les dépenses globales : un marché peut comporter plusieurs titulaires.

## Démonstrations

Les vidéos de démonstration sont disponibles dans le dossier [`docs/videos`](docs/videos/) :

- [Présentation générale](docs/videos/publicspend_intelligence.mp4)
- [Market Analysis](docs/videos/market_analysis.mp4)
- [Supplier Intelligence](docs/videos/supplier_intelligence.mp4)

## Installation

### Prérequis

- Python
- PostgreSQL 17
- Docker Desktop
- dbt avec son adaptateur PostgreSQL
- Power BI Desktop

### Configuration

Cloner le dépôt :

```bash
git clone https://github.com/russelpere8-crypto/PublicSpend-Intelligence.git
cd PublicSpend-Intelligence
```

Créer un environnement local à partir de l'exemple :

```bash
cp .env.example .env
```

Renseigner son propre mot de passe PostgreSQL dans `.env`, puis démarrer le service :

```bash
docker compose up -d
```

Configurer ensuite les profils dbt locaux et les paramètres de connexion à PostgreSQL avant d'exécuter les transformations.

## Structure du projet

```text
PublicSpend-Intelligence/
├── analytics/
├── dashboard/
├── dbt/
├── docs/
│   └── videos/
├── ingestion/
├── publicspend_dbt/
├── scripts/
├── src/
├── tests/
├── transformations/
├── .env.example
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
└── README.md
```

## Auteur

**Russel Pere**

Étudiant en cycle ingénieur à ESIGELEC, intéressé par le Data Engineering, la Data Analytics et l'intelligence artificielle.

- GitHub : [russelpere8-crypto](https://github.com/russelpere8-crypto)

---

*PublicSpend Intelligence — Transformer les données de la commande publique en intelligence décisionnelle.*
