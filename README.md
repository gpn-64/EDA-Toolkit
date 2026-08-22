# EDA-Toolkit

Quelques fonctions utilitaires pour explorer rapidement un nouveau dataset avant de commencer une vraie analyse. Rien de sophistiqué, mais ça couvre les bases : structure, qualité des données, distributions, corrélations et outliers.

## Installation

Aucune dépendance particulière à installer, à part `pandas` et `numpy` :

```bash
pip install pandas numpy
```

Puis copiez `eda_toolkit_simple.py` dans votre projet.

## Utilisation

```python
import pandas as pd
from eda_toolkit_simple import run_eda

df = pd.read_csv("data.csv")
run_eda(df)

# si vous connaissez la clé primaire, vous pouvez la préciser
run_eda(df, key_col="user_id")
```

`run_eda` enchaîne automatiquement toutes les vérifications ci-dessous et affiche un rapport dans la console.

## Fonctions disponibles

| Fonction | Description |
|---|---|
| `check_structure(df, key_col=None)` | Nombre de lignes/colonnes, types de colonnes, et validation de la clé primaire si `key_col` est fourni. |
| `check_quality(df)` | Pourcentage de valeurs manquantes par colonne, détection de valeurs "placeholder" (`n/a`, `tbd`, `999999`, ...), et un flag d'alerte par colonne. Retourne un `DataFrame`. |
| `check_distributions(df)` | Statistiques descriptives et skewness pour les colonnes numériques, top valeurs pour les colonnes catégorielles/texte, et plage min/max pour les colonnes de dates. |
| `check_correlations(df, threshold=0.7)` | Liste les paires de colonnes numériques dont la corrélation dépasse le seuil donné. |
| `check_outliers(df, iqr_multiplier=1.5)` | Détecte les outliers par colonne numérique via la méthode IQR. Retourne un `DataFrame` récapitulatif. |
| `run_eda(df, key_col=None)` | Lance toutes les vérifications ci-dessus dans l'ordre. |

Chaque fonction peut aussi être appelée séparément si vous ne voulez qu'une partie du rapport.

## Exemple de sortie

```
========================================
STRUCTURE
========================================
Number of rows: 1000
Number of columns: 8
...

========================================
QUALITY
========================================
   column  pct_missing  n_unique                flag
      age         12.5        45  some missing values
...
```

## Limites

- La détection des valeurs "placeholder" est basée sur une liste fixe (`PLACEHOLDER_VALUES`), pas exhaustive.
- La détection des outliers utilise uniquement la méthode IQR (pas de z-score, pas d'isolation forest, etc.).
- Pensé pour une exploration rapide en console, pas pour générer des rapports ou graphiques.
