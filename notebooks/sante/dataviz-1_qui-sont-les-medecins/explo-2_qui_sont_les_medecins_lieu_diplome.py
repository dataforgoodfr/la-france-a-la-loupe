import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [DV1] Exploration de la table effectifs_par_lieu_diplome (Issue #121)

    ## 1. Présentation

    - **Source** : `Médecins RPPS 2012-2026.xlsx`, DREES, « La démographie des professionnels de santé depuis 2012 », publié le 2 juillet 2026, Licence Ouverte v2.0
    - **Lien** : https://data.drees.solidarites-sante.gouv.fr/explore/dataset/la-demographie-des-professionnels-de-sante-depuis-2012/information/
    - **Table** : onglet `effectifs_par_lieu_diplome`. Une ligne = une région d'activité × une région d'obtention du diplôme × une spécialité, avec le nombre de médecins de 2012 à 2026
    - **Champ** : médecins inscrits à l'Ordre, actifs au 1er janvier, exerçant en France métropolitaine ou dans les DROM (Lisez-moi DREES). Région d'activité = celle de l'activité la plus récente
    """)


@app.cell
def _():
    # marimo pour le notebook, polars pour lire et manipuler les tableaux
    import marimo as mo
    import polars as pl

    return mo, pl


@app.cell
def _(mo, pl):
    # Dossier de la table dans le lake (data/dev/lake/sante)
    dossier_table = "medecins_rpps_2012_2026_effectifs_par_lieu_diplome"

    # Chemin vers le lake, à partir du dossier du notebook
    chemin_lake = mo.notebook_dir() / "../../../data/dev/lake/sante"

    # Lecture de tous les fichiers parquet du dossier dans un seul tableau
    table = pl.read_parquet(f"{chemin_lake}/{dossier_table}/*.parquet")
    return (table,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Profilage

    ### 2.1 Structure
    """)


@app.cell
def _(mo, table):
    # mo.vstack affiche plusieurs éléments les uns sous les autres
    mo.vstack(
        [
            # Nombre de lignes et de colonnes
            mo.md(f"**Dimensions** : {table.height} lignes × {table.width} colonnes"),
            # Aperçu des 10 premières lignes, avec le type de chaque colonne
            table.head(10),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : 4909 lignes × 19 colonnes. Une ligne = une région d'activité × une région de diplôme × une spécialité, avec le nombre de médecins de 2012 à 2026. Types corrects : texte pour les 4 colonnes de découpage, nombres entiers pour les 15 colonnes d'effectifs.

    ### 2.2 Complétude
    """)


@app.cell
def _(pl, table):
    # Résumé de chaque colonne : nombre de valeurs, valeurs vides (null_count), min, max, moyenne
    table.describe().with_columns(pl.col(pl.Float64).round(1))


@app.cell
def _(pl, table):
    # Part des effectifs égaux à 0 (en %) : nombre de zéros / nombre total de cases de nombres
    effectifs_seuls = table.select(pl.col(pl.Int64, pl.Float64))
    nb_zeros = (effectifs_seuls == 0).sum().sum_horizontal()[0]
    nb_cases = effectifs_seuls.height * effectifs_seuls.width
    round(nb_zeros / nb_cases * 100, 1)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune case vide. Effectifs de 0 à 242185 (total France en 2026). 8,6 % des effectifs valent 0 : probablement des combinaisons sans médecin, comme dans `effectifs` (non vérifié dans l'Excel).

    ### 2.3 Valeurs possibles de chaque colonne
    """)


@app.cell
def _(mo, pl, table):
    # Tableau avec une ligne par colonne de la table
    _lignes = []
    for _colonne in table.columns:
        _serie = table[_colonne]
        # Liste des valeurs, seulement pour les colonnes texte qui en ont 20 ou moins
        # (sinon la liste serait trop longue à lire)
        _valeurs = ""
        if _serie.dtype == pl.String and _serie.n_unique() <= 20:
            _valeurs = ", ".join(_serie.drop_nulls().unique().sort())
        _lignes.append(
            {
                "colonne": _colonne,
                "nb de valeurs": _serie.n_unique(),
                "min": str(_serie.min()),
                "max": str(_serie.max()),
                "valeurs": _valeurs,
            }
        )
    mo.ui.table(_lignes, page_size=25, selection=None)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :
    - 4 colonnes de découpage : `region` (région d'activité, 19 + total), `region_diplome` (région du diplôme, 15 + total), `specialites_agregees`, `specialites` (14 groupes, pas le détail).
    - `region_diplome` contient `99-Etranger` et `98-Région inconnue` : c'est la seule information sur l'origine du diplôme. L'étranger n'est pas découpé (UE / hors UE, pays).
    - Pas de département, pas de sexe, d'âge ni de mode d'exercice.
    - Valeurs de total : `00-Ensemble`, sauf `specialites_agregees` (`0-Ensemble`).

    ### 2.4 Unicité
    """)


@app.cell
def _(mo, pl, table):
    # La clé : les colonnes texte, qui décrivent une ligne (region, region_diplome...)
    cle = table.select(pl.col(pl.String)).columns

    # Une ligne en double = deux lignes identiques ; une clé en double = deux lignes
    # qui décrivent la même chose (même région, même région de diplôme...)
    mo.md(f"""
    - Clé : {cle}
    - Lignes en double : **{table.is_duplicated().sum()}**
    - Clés en double : **{table.select(cle).is_duplicated().sum()}**
    """)
    return (cle,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucun doublon. Les 4 colonnes de découpage forment une clé unique.

    ### 2.5 Cohérence
    """)


@app.cell
def _(pl, table):
    # Nombre de valeurs négatives dans chaque colonne de nombres (on attend 0)
    table.select((pl.col(pl.Int64, pl.Float64) < 0).sum())


@app.cell
def _(mo, pl, table):
    # Vérifier qu'une ligne de total est égale à la somme de son détail (2026)
    # Région de diplôme : Ensemble = somme des régions de diplôme
    _totaux = table.filter(pl.col("region_diplome") == "00-Ensemble")
    _detail = table.filter(pl.col("region_diplome") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "region",
        "specialites_agregees",
        "specialites",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Région de diplôme : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table):
    # Région d'activité : Ensemble = somme des régions
    _totaux = table.filter(pl.col("region") == "00-Ensemble")
    _detail = table.filter(pl.col("region") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "region_diplome",
        "specialites_agregees",
        "specialites",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Région d'activité : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table):
    # Spécialités : Ensemble = somme des spécialités
    _totaux = table.filter(pl.col("specialites") == "00-Ensemble")
    _detail = table.filter(pl.col("specialites") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "region",
        "region_diplome",
        "specialites_agregees",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Spécialités : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table):
    # Spécialités agrégées : Ensemble = Médecine générale + Autres spécialités
    # On ne garde que les lignes « toutes spécialités », sinon on mélangerait les deux niveaux
    _lignes = table.filter(pl.col("specialites") == "00-Ensemble")
    _totaux = _lignes.filter(pl.col("specialites_agregees") == "0-Ensemble")
    _detail = _lignes.filter(pl.col("specialites_agregees") != "0-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "region",
        "region_diplome",
        "specialites",
    ]
    _valeur = "effectif_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(pl.col(_valeur).sum().alias("somme_detail"))
    _comparaison = _totaux.join(_sommes, on=_cles)
    _ecarts = _comparaison.filter(pl.col(_valeur) != pl.col("somme_detail"))
    mo.md(
        f"Spécialités agrégées : combinaisons comparées : {_comparaison.height} ; écarts : **{_ecarts.height}**"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune valeur négative. Les totaux sont cohérents sur les 4 colonnes de découpage (0 écart). Limite : vérifié sur 2026 seulement.

    ### 2.6 Évolution
    """)


@app.cell
def _(mo, pl, table):
    # Garder la ligne où chaque colonne de découpage est à sa valeur de total
    ligne_total = table.filter(
        pl.col("region") == "00-Ensemble",
        pl.col("region_diplome") == "00-Ensemble",
        pl.col("specialites_agregees") == "0-Ensemble",
        pl.col("specialites") == "00-Ensemble",
    )

    # Passer les colonnes d'années en lignes (une ligne par année),
    # puis calculer l'écart avec l'année précédente
    evolution = (
        ligne_total.select(pl.col(pl.Int64, pl.Float64))
        .unpivot(variable_name="annee", value_name="valeur")
        .with_columns(variation=pl.col("valeur").diff())
    )
    mo.ui.table(evolution, page_size=20, selection=None)
    return (evolution,)


@app.cell
def _(mo, pl, table):
    # Propre à cette table : évolution des diplômés à l'étranger et des régions inconnues
    # On garde la France entière et toutes les spécialités, puis les deux catégories
    categories = table.filter(
        pl.col("region") == "00-Ensemble",
        pl.col("specialites_agregees") == "0-Ensemble",
        pl.col("specialites") == "00-Ensemble",
        pl.col("region_diplome").is_in(["99-Etranger", "98-Région inconnue"]),
    )

    # Une ligne par année, une colonne par catégorie
    evolution_categories = (
        categories.select("region_diplome", pl.col(pl.Int64, pl.Float64))
        .unpivot(index="region_diplome", variable_name="annee", value_name="valeur")
        .pivot(on="region_diplome", index="annee", values="valeur")
    )
    mo.ui.table(evolution_categories, page_size=20, selection=None)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :
    - La série France entière est identique, année par année, à celle de la table `effectifs` (même anomalie 2019 : +18, même accélération 2024-2026). Les deux tables sont cohérentes entre elles.
    - Anomalie 2024 : les diplômés à l'étranger baissent pour la seule fois de la série (24006 en 2023, 23961 en 2024), pendant que les régions de diplôme inconnues passent de 417 à 1242. Probablement un effet de l'extraction 2024 (faite au 30 septembre) : à vérifier.

    ### 2.7 Conformité
    """)


@app.cell
def _(mo, table):
    # Liste des valeurs de la colonne géographique, pour vérifier le format des codes
    colonne_geo = "region"

    mo.ui.table(
        table.select(colonne_geo).unique().sort(colonne_geo),
        page_size=10,
        selection=None,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :
    - Codes région sur 2 chiffres, conformes au code INSEE (`11`, `84`, `93`...).
    - Libellés irréguliers : espace en trop (`75-Nouvelle Aquitaine `), apostrophe manquante (`Côte d Azur`), et libellés différents entre `region` et `region_diplome` (`Hauts de France` / `Hauts-de-France`, `Rhône-Alpes` / `Rhone Alpes`).
    - Hors carte : `99-COM ou etranger` (activité, hors du champ du Lisez-moi : 5 médecins en 2012, 22 en 2026), `99-Etranger` et `98-Région inconnue` (diplôme).
    - `region_diplome` : `01-Antilles-Guyane` regroupe trois territoires ; ni Corse ni Réunion, car aucune ne délivrait le diplôme de docteur sur la période (Corse : premier cycle seulement, [Université de Corse](https://applisweb.universita.corsica/stockage_public/fiches_diplomes/files/CST_DIPLOME_FGSM_DIPDEFORGENENSCIMED_0.pdf) ; Réunion : second cycle ouvert en 2023, [Université de La Réunion](https://www.univ-reunion.fr/en/pages/luniversite-de-la-reunion-accueille-50-etudiants-pour-la-rentree-du-second-cycle-de-medecine/), diplôme à partir de 2025-2026, [arrêté du 28/07/2025](https://www.enseignementsup-recherche.gouv.fr/fr/bo/2025/Hebdo31/MENS2522205A)).

    ## 3. Validation
    """)


@app.cell
def _(evolution):
    # Le total de la dernière année (dernière ligne de 2.6), à comparer au chiffre publié
    evolution.tail(1)


@app.cell
def _(pl, table):
    # Part des médecins diplômés à l'étranger en 2012 et en 2026, à comparer au chiffre DREES
    # On garde la France entière et toutes les spécialités, une ligne par région de diplôme
    france_par_diplome = table.filter(
        pl.col("region") == "00-Ensemble",
        pl.col("specialites_agregees") == "0-Ensemble",
        pl.col("specialites") == "00-Ensemble",
    )
    # Ligne du total (toutes régions de diplôme) et ligne « Etranger »
    total = france_par_diplome.filter(pl.col("region_diplome") == "00-Ensemble")
    etranger = france_par_diplome.filter(pl.col("region_diplome") == "99-Etranger")

    # Part = diplômés à l'étranger / total, en pourcentage arrondi à 1 chiffre
    # ([0] : la valeur de la seule ligne)
    _part_2012 = etranger["effectif_2012"][0] / total["effectif_2012"][0] * 100
    _part_2026 = etranger["effectif_2026"][0] / total["effectif_2026"][0] * 100
    {"part 2012 (%)": round(_part_2012, 1), "part 2026 (%)": round(_part_2026, 1)}


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Indicateur | Ce notebook | Chiffre publié | Source |
    |---|---|---|---|
    | Médecins en activité 2026 | 242185 | 242200 | [Communiqué DREES du 02/07/2026](https://drees.solidarites-sante.gouv.fr/communique-de-presse-jeux-de-donnees/jeux-de-donnees/260702-medecins-supplementaires-en-activite-en-France-au-1er-janvier-2026) |
    | Diplômés à l'étranger 2012 | 6,6 % | 7 % | [Communiqué DREES du 02/07/2026](https://drees.solidarites-sante.gouv.fr/communique-de-presse-jeux-de-donnees/jeux-de-donnees/260702-medecins-supplementaires-en-activite-en-France-au-1er-janvier-2026) |
    | Diplômés à l'étranger 2026 | 11,3 % | 11 % | [Communiqué DREES du 02/07/2026](https://drees.solidarites-sante.gouv.fr/communique-de-presse-jeux-de-donnees/jeux-de-donnees/260702-medecins-supplementaires-en-activite-en-France-au-1er-janvier-2026) |

    **Constat** : total identique à la DREES et à la table `effectifs`. Part des diplômés à l'étranger égale aux chiffres DREES, à l'arrondi près.

    ## 4. Utilité pour la DV1

    | Question | Oui / En partie / Non | Pourquoi |
    |---|---|---|
    | Où sont-ils ? | En partie | Par région seulement ; la table `effectifs` est plus fine (département) |
    | Comment travaillent-ils ? | Non | Pas de mode d'exercice, seulement la spécialité |
    | D'où viennent-ils ? | En partie | Part des diplômés à l'étranger (sans distinction UE / hors UE ni pays) ; croisement région du diplôme × région d'activité, utilisable seulement pour les régions de métropole (DROM regroupés, La Réunion absente, libellés différents) |

    ## 5. Conclusion

    - **Verdict** : table fiable (2.2, 2.4, 2.5 ; même total que la DREES, 3). Elle apporte le lieu du diplôme, que `effectifs` n'a pas : utile en partie pour « d'où viennent-ils ? ».
    - **Pièges** : lignes de total `00-Ensemble` / `0-Ensemble` à ne pas additionner avec le détail ; « Etranger » mélange UE et hors UE ; diplômé à l'étranger ne veut pas dire médecin étranger (des Français formés à l'étranger sont comptés) ; point 2024 de la catégorie « Etranger » à ne pas interpréter sans précaution ; pour la Corse et La Réunion, aucun médecin ne peut être diplômé dans sa région d'exercice, puisqu'elles ne délivraient pas de diplôme (2.7) : à exclure d'un calcul de mobilité.
    - **Nettoyages** : séparer code et libellé ; harmoniser les libellés de région entre `region` et `region_diplome` ; écarter `99-COM ou etranger`, `99-Etranger` et `98-Région inconnue` pour la carte.
    - **Questions ouvertes** : cohérence des totaux non vérifiée sur les années 2012 à 2025 ; anomalie 2019 (la même que dans `effectifs`) ; anomalie 2024 sur « Etranger » et « Région inconnue » ; dans quelle région sont comptés les médecins formés à La Réunion avant 2025 (hypothèse non sourcée : Nouvelle-Aquitaine, faculté de Bordeaux).
    - **Pistes** : mobilité des médecins entre région du diplôme et région d'activité (métropole) ; compléter avec une source sur les diplômes hors UE pour distinguer UE / hors UE ; explorer `densites` pour la carte.
    """)


if __name__ == "__main__":
    app.run()
