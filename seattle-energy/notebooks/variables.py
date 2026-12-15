"""Variables créées dans le notebook 03, réutilisées pour la modélisation."""

import re

import numpy as np
import pandas as pd

USAGES_A_REPERER = {
    "Laboratory": "a_laboratoire",
    "Swimming Pool": "a_piscine",
    "Office": "a_bureaux_secondaires",
    "Restaurant": "a_restaurant",
}


def decouper_usages(texte):
    """Découpe la liste des usages, sans couper dans les parenthèses."""
    if pd.isna(texte):
        return []
    return [usage.strip() for usage in re.split(r",\s*(?![^()]*\))", texte)]


def calculer_niveau_data_center(donnees):
    """Classe chaque bâtiment selon la place qu'y occupe un data center.

    0 : aucun, 1 : petit ou surface inconnue, 2 : au moins 2 % de la
    surface, 3 : usage principal.
    """
    liste = donnees["ListOfAllPropertyUseTypes"].apply(decouper_usages)
    present = liste.apply(lambda usages: "Data Center" in usages)
    principal = donnees["LargestPropertyUseType"] == "Data Center"

    surface = 0
    for rang in ["SecondLargest", "ThirdLargest"]:
        est_data_center = donnees[f"{rang}PropertyUseType"] == "Data Center"
        surface = surface + donnees[f"{rang}PropertyUseTypeGFA"].where(
            est_data_center, 0
        )
    part = surface / donnees["PropertyGFATotal"]

    return pd.Series(
        np.select([principal, part >= 0.02, present], [3, 2, 1], default=0),
        index=donnees.index,
    )


def ajouter_variables(donnees):
    """Ajoute les variables créées à l'étape 6 du notebook 03."""
    donnees = donnees.copy()
    donnees["part_parking"] = (
        donnees["PropertyGFAParking"] / donnees["PropertyGFATotal"]
    )
    liste = donnees["ListOfAllPropertyUseTypes"].apply(decouper_usages)
    for usage, nom in USAGES_A_REPERER.items():
        donnees[nom] = (
            liste.apply(lambda usages: usage in usages)
            & (donnees["LargestPropertyUseType"] != usage)
        ).astype(int)
    donnees["niveau_data_center"] = calculer_niveau_data_center(donnees)
    return donnees