import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [DV1] Exploration de la table densites (Issue #121)

    ## 1. Présentation

    - **Source** : `Médecins RPPS 2012-2026.xlsx`, DREES, « La démographie des professionnels de santé depuis 2012 », publié le 2 juillet 2026, Licence Ouverte v2.0
    - **Lien** : https://data.drees.solidarites-sante.gouv.fr/explore/dataset/la-demographie-des-professionnels-de-sante-depuis-2012/information/
    - **Table** : onglet `densites`. Une ligne = un territoire × une spécialité × un mode d'exercice × une tranche d'âge × un sexe, avec la densité de médecins de 2012 à 2026
    - **Champ** : médecins inscrits à l'Ordre, actifs au 1er janvier, exerçant en France métropolitaine ou dans les DROM (Lisez-moi DREES). Densité = nombre de médecins au 1er janvier pour 100000 habitants, population estimée par l'INSEE au 1er janvier de la même année, toujours la population totale (même pour les pédiatres ou les gynécologues). Les densités sont recalculées chaque année avec les dernières estimations de l'INSEE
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
    dossier_table = "medecins_rpps_2012_2026_densites"

    # Chemin vers le lake, à partir du dossier du notebook
    chemin_lake = mo.notebook_dir() / "../../../data/dev/lake/sante"

    # Lecture de tous les fichiers parquet du dossier dans un seul tableau
    table = pl.read_parquet(f"{chemin_lake}/{dossier_table}/*.parquet")
    return chemin_lake, table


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
    **Constat** : 301320 lignes × 23 colonnes, exactement le même nombre de lignes et les mêmes 8 colonnes de découpage que `effectifs`. Types corrects : texte pour les 8 colonnes de découpage, nombres à virgule pour les 15 colonnes de densité.

    ### 2.2 Complétude
    """)


@app.cell
def _(pl, table):
    # Résumé de chaque colonne : nombre de valeurs, valeurs vides (null_count), min, max, moyenne
    table.describe().with_columns(pl.col(pl.Float64).round(1))


@app.cell
def _(pl, table):
    # Part des valeurs égales à 0 (en %) : nombre de zéros / nombre total de cases de nombres
    valeurs = table.select(pl.col(pl.Int64, pl.Float64))
    nb_zeros = (valeurs == 0).sum().sum_horizontal()[0]
    nb_cases = valeurs.height * valeurs.width
    round(nb_zeros / nb_cases * 100, 1)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune case vide. Densités de 0 à 970,21 (Paris en 2026), arrondies à 2 chiffres après la virgule. 26,3 % des densités valent 0. Presque tous sont de vrais zéros, déjà présents dans la table `effectifs` (26 % de zéros, voir le notebook `explo-1_qui_sont_les_medecins_effectifs.py`) ; le reste vient de l'arrondi (voir 2.6).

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
    - Mêmes colonnes de découpage et mêmes valeurs que `effectifs` : `territoire` (4), `region` (20), `departement` (103), `specialites_agregees` (3), `specialites` (15), `exercice` (5), `tranche_age` (12), `sexe` (3).
    - Valeurs de total : `0-France entière`, `00-Ensemble` (`region`, `specialites_agregees`, `specialites`, `tranche_age`), `000-Ensemble` (`departement`), `0-Ensemble` (`exercice`, `sexe`).

    ### 2.4 Unicité
    """)


@app.cell
def _(mo, pl, table):
    # La clé : les colonnes texte, qui décrivent une ligne (les découpages)
    cle = table.select(pl.col(pl.String)).columns

    # Une ligne en double = deux lignes identiques ; une clé en double = deux lignes
    # qui décrivent la même chose (mêmes valeurs dans toutes les colonnes de la clé)
    mo.md(f"""
    - Clé : {cle}
    - Lignes en double : **{table.is_duplicated().sum()}**
    - Clés en double : **{table.select(cle).is_duplicated().sum()}**
    """)
    return (cle,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucun doublon. Les 8 colonnes de découpage forment une clé unique.

    ### 2.5 Cohérence
    """)


@app.cell
def _(pl, table):
    # Nombre de valeurs négatives dans chaque colonne de nombres (on attend 0)
    table.select((pl.col(pl.Int64, pl.Float64) < 0).sum())


@app.cell
def _(mo, pl, table):
    # Vérifier qu'une ligne de total est égale à la somme de son détail (2026)
    # Les densités sont arrondies à 2 chiffres : chaque arrondi peut décaler une valeur
    # de 0,005 au plus, d'où un écart toléré
    # Sexe : Ensemble = Hommes + Femmes
    _totaux = table.filter(pl.col("sexe") == "0-Ensemble")
    _detail = table.filter(pl.col("sexe") != "0-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "exercice",
        "tranche_age",
    ]
    _valeur = "densite_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(
        pl.col(_valeur).sum().alias("somme_detail"),
        pl.len().alias("nb_detail"),
    )
    _comparaison = _totaux.join(_sommes, on=_cles)
    # Écart sans signe entre le total et la somme du détail
    _ecart = (pl.col(_valeur) - pl.col("somme_detail")).abs()
    # Écart toléré à cause de l'arrondi : 0,005 par ligne (détail + total)
    _tolere = 0.005 * (pl.col("nb_detail") + 1)
    _ecarts = _comparaison.filter(_ecart > _tolere)
    mo.md(
        f"Sexe : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table):
    # Âge : Ensemble = somme des tranches d'âge
    _totaux = table.filter(pl.col("tranche_age") == "00-Ensemble")
    _detail = table.filter(pl.col("tranche_age") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "exercice",
        "sexe",
    ]
    _valeur = "densite_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(
        pl.col(_valeur).sum().alias("somme_detail"),
        pl.len().alias("nb_detail"),
    )
    _comparaison = _totaux.join(_sommes, on=_cles)
    # Écart sans signe entre le total et la somme du détail
    _ecart = (pl.col(_valeur) - pl.col("somme_detail")).abs()
    # Écart toléré à cause de l'arrondi : 0,005 par ligne (détail + total)
    _tolere = 0.005 * (pl.col("nb_detail") + 1)
    _ecarts = _comparaison.filter(_ecart > _tolere)
    mo.md(
        f"Âge : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table):
    # Mode d'exercice : Ensemble = somme des modes
    _totaux = table.filter(pl.col("exercice") == "0-Ensemble")
    _detail = table.filter(pl.col("exercice") != "0-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "specialites",
        "tranche_age",
        "sexe",
    ]
    _valeur = "densite_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(
        pl.col(_valeur).sum().alias("somme_detail"),
        pl.len().alias("nb_detail"),
    )
    _comparaison = _totaux.join(_sommes, on=_cles)
    # Écart sans signe entre le total et la somme du détail
    _ecart = (pl.col(_valeur) - pl.col("somme_detail")).abs()
    # Écart toléré à cause de l'arrondi : 0,005 par ligne (détail + total)
    _tolere = 0.005 * (pl.col("nb_detail") + 1)
    _ecarts = _comparaison.filter(_ecart > _tolere)
    mo.md(
        f"Mode d'exercice : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table):
    # Spécialités : Ensemble = somme des spécialités
    _totaux = table.filter(pl.col("specialites") == "00-Ensemble")
    _detail = table.filter(pl.col("specialites") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites_agregees",
        "exercice",
        "tranche_age",
        "sexe",
    ]
    _valeur = "densite_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(
        pl.col(_valeur).sum().alias("somme_detail"),
        pl.len().alias("nb_detail"),
    )
    _comparaison = _totaux.join(_sommes, on=_cles)
    # Écart sans signe entre le total et la somme du détail
    _ecart = (pl.col(_valeur) - pl.col("somme_detail")).abs()
    # Écart toléré à cause de l'arrondi : 0,005 par ligne (détail + total)
    _tolere = 0.005 * (pl.col("nb_detail") + 1)
    _ecarts = _comparaison.filter(_ecart > _tolere)
    mo.md(
        f"Spécialités : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table):
    # Spécialités agrégées : Ensemble = Médecine générale + Autres spécialités
    # On ne garde que les lignes « toutes spécialités », sinon on mélangerait les deux niveaux
    _lignes = table.filter(pl.col("specialites") == "00-Ensemble")
    _totaux = _lignes.filter(pl.col("specialites_agregees") == "00-Ensemble")
    _detail = _lignes.filter(pl.col("specialites_agregees") != "00-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "departement",
        "specialites",
        "exercice",
        "tranche_age",
        "sexe",
    ]
    _valeur = "densite_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(
        pl.col(_valeur).sum().alias("somme_detail"),
        pl.len().alias("nb_detail"),
    )
    _comparaison = _totaux.join(_sommes, on=_cles)
    # Écart sans signe entre le total et la somme du détail
    _ecart = (pl.col(_valeur) - pl.col("somme_detail")).abs()
    # Écart toléré à cause de l'arrondi : 0,005 par ligne (détail + total)
    _tolere = 0.005 * (pl.col("nb_detail") + 1)
    _ecarts = _comparaison.filter(_ecart > _tolere)
    mo.md(
        f"Spécialités agrégées : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell
def _(mo, pl, table):
    # Département : on s'attend à des écarts (chaque département a sa population)
    _totaux = table.filter(pl.col("departement") == "000-Ensemble")
    _detail = table.filter(pl.col("departement") != "000-Ensemble")
    # Colonnes qui relient un total à son détail : toutes sauf celle qu'on vérifie
    _cles = [
        "territoire",
        "region",
        "specialites_agregees",
        "specialites",
        "exercice",
        "tranche_age",
        "sexe",
    ]
    _valeur = "densite_2026"

    # Somme du détail, puis comparaison avec la ligne de total
    _sommes = _detail.group_by(_cles).agg(
        pl.col(_valeur).sum().alias("somme_detail"),
        pl.len().alias("nb_detail"),
    )
    _comparaison = _totaux.join(_sommes, on=_cles)
    # Écart sans signe entre le total et la somme du détail
    _ecart = (pl.col(_valeur) - pl.col("somme_detail")).abs()
    # Écart toléré à cause de l'arrondi : 0,005 par ligne (détail + total)
    _tolere = 0.005 * (pl.col("nb_detail") + 1)
    _ecarts = _comparaison.filter(_ecart > _tolere)
    mo.md(
        f"Département : combinaisons comparées : {_comparaison.height} ; écarts au-delà de l'arrondi : **{_ecarts.height}**"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :
    - Aucune valeur négative.
    - Sexe, âge, mode d'exercice, spécialité : les totaux sont égaux à la somme du détail, aux arrondis près (0 écart au-delà de l'arrondi). C'est possible parce que toutes les densités d'un même territoire sont divisées par la même population.
    - Département : la somme ne marche pas, et c'est normal. Chaque département a sa propre population, on ne peut pas additionner des densités de territoires différents.
    - Limite : vérifié sur 2026 seulement.

    ### 2.6 Évolution
    """)


@app.cell
def _(mo, pl, table):
    # Garder la ligne où chaque colonne de découpage est à sa valeur de total
    ligne_total = table.filter(
        pl.col("territoire") == "0-France entière",
        pl.col("region") == "00-Ensemble",
        pl.col("departement") == "000-Ensemble",
        pl.col("specialites_agregees") == "00-Ensemble",
        pl.col("specialites") == "00-Ensemble",
        pl.col("exercice") == "0-Ensemble",
        pl.col("tranche_age") == "00-Ensemble",
        pl.col("sexe") == "0-Ensemble",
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
def _(chemin_lake, cle, mo, pl, table):
    # Propre à cette table : la comparer avec la table effectifs, qui a la même clé.
    # Densité = effectif / population × 100000, donc population = effectif / densité × 100000.
    effectifs = pl.read_parquet(
        f"{chemin_lake}/medecins_rpps_2012_2026_effectifs/*.parquet"
    )

    # On associe chaque ligne de densites à la ligne de effectifs qui a la même clé.
    # how="inner" : on ne garde que les lignes présentes dans les deux tables.
    # Si on retrouve autant de lignes que dans densites, chaque ligne de densites
    # a sa correspondance dans effectifs (aucune ligne perdue).
    densites_et_effectifs = table.join(effectifs, on=cle, how="inner")

    # Lignes où la densité vaut 0 alors qu'il y a des médecins
    densite_zero = densites_et_effectifs.filter(
        pl.col("densite_2026") == 0, pl.col("effectif_2026") > 0
    )

    # Population retrouvée par territoire : une ligne par département (et les totaux),
    # tous médecins confondus
    population = densites_et_effectifs.filter(
        pl.col("specialites_agregees") == "00-Ensemble",
        pl.col("specialites") == "00-Ensemble",
        pl.col("exercice") == "0-Ensemble",
        pl.col("tranche_age") == "00-Ensemble",
        pl.col("sexe") == "0-Ensemble",
    ).select(
        "territoire",
        "region",
        "departement",
        "effectif_2012",
        "densite_2012",
        "densite_2013",
        "effectif_2026",
        "densite_2026",
        population_2026=(
            pl.col("effectif_2026") / pl.col("densite_2026") * 100000
        ).round(0),
    )

    mo.vstack(
        [
            mo.md(f"""
    - Lignes de densites : **{table.height}** ; lignes de effectifs : **{effectifs.height}** ; lignes retrouvées dans les deux : **{densites_et_effectifs.height}**
    - Densité 2026 à 0 avec au moins un médecin : **{densite_zero.height}** lignes (effectif le plus grand : **{densite_zero["effectif_2026"].max()}**)
    """),
            mo.ui.table(population, page_size=10, selection=None),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :
    - France entière : 330,97 en 2012, 350,58 en 2026. Baisse en 2019 (-1,3), quand les effectifs stagnent (+18, notebook `explo-1_qui_sont_les_medecins_effectifs.py`) et que la population augmente ; hausse plus forte de 2024 à 2026.
    - Chaque ligne de `densites` a sa ligne dans `effectifs` (301320 sur 301320).
    - Arrondi : 962 lignes ont une densité de 0 en 2026 alors qu'il y a des médecins (jusqu'à 22).
    - Population retrouvée : 69,1 millions d'habitants pour la France entière en 2026.
    - Mayotte : densité de 0 en 2012 et 2013 malgré des médecins (164 en 2012) ; population INSEE absente ? (à vérifier).
    - `99-COM ou etranger` : densité de 0 en 2012 et 2026 (22 médecins en 2026), hors du champ du Lisez-moi (métropole et DROM).

    ### 2.7 Conformité
    """)


@app.cell
def _(mo, table):
    # Liste des valeurs de la colonne géographique, pour vérifier le format des codes
    colonne_geo = "departement"

    mo.ui.table(
        table.select(colonne_geo).unique().sort(colonne_geo),
        page_size=10,
        selection=None,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :
    - 101 départements + `000-Ensemble` + `999- COM ou Etranger`. Codes sur 3 caractères (`001`, `02A`, `976`), alors que le code INSEE d'un département de métropole s'écrit sur 2 (`01`, `2A`).
    - Séparateur irrégulier entre code et libellé : `001 -Ain`, `972 - Martinique`, `999- COM ou Etranger`.
    - Mêmes libellés de région que `effectifs` (espace en trop dans `75-Nouvelle Aquitaine `, `Côte d Azur` sans apostrophe).

    ## 3. Validation
    """)


@app.cell
def _(evolution):
    # Le total de la dernière année (dernière ligne de 2.6), à comparer au chiffre publié
    evolution.tail(1)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Indicateur | Ce notebook | Chiffre publié | Source |
    |---|---|---|---|
    | Densité France entière 2026 | 350,58 | à chercher | |

    **Constat** : mêmes combinaisons de lignes que `effectifs` (2.6). Comparaison avec la densité publiée par la DREES : pas encore faite, chiffre à trouver.

    ## 4. Utilité pour la DV1

    | Question | Oui / En partie / Non | Pourquoi |
    |---|---|---|
    | Où sont-ils ? | Oui | Densité par département et par région, l'indicateur qui permet de comparer des territoires de tailles différentes sur une carte ; aussi par spécialité, âge, sexe et mode d'exercice. Couvre la métropole et les DROM, le périmètre de la DV1 (les COM n'en font pas partie) |
    | Comment travaillent-ils ? | En partie | Pas de durée de travail ; le mode d'exercice (libéral, mixte, salarié hospitalier, autre salarié) donne une idée du lieu d'exercice, comme dans `effectifs` |
    | D'où viennent-ils ? | Non | Pas de lieu de diplôme ni de nationalité |

    ## 5. Conclusion

    - **Verdict** : table fiable (2.2, 2.4 ; totaux cohérents aux arrondis près, 2.5). Elle apporte la densité DREES prête à l'emploi, que `effectifs` n'a pas : utile pour la carte de « où sont-ils ? ».
    - **Pièges** : on ne peut pas additionner les densités de plusieurs territoires, chacun a sa population (2.5) ; densités arrondies à 2 chiffres, certaines valent 0 alors qu'il y a des médecins (2.6) ; densité calculée sur toute la population, même pour les pédiatres ou les gynécologues (Lisez-moi) ; le médecin est compté là où il travaille, pas là où vivent ses patients (Lisez-moi) ; la DREES recalcule les densités à chaque publication, elles peuvent donc différer des chiffres publiés les années précédentes (Lisez-moi).
    - **Nettoyages** : séparer code et libellé ; codes département sur 3 caractères à ramener au code INSEE ; écarter `99-COM ou etranger` (hors du périmètre de la DV1) ; Mayotte 2012 et 2013 à 0 à traiter comme une valeur manquante.
    - **Questions ouvertes** : densité France entière publiée par la DREES (partie 3, à trouver) ; population : quelle estimation INSEE la DREES utilise-t-elle, et faut-il recalculer les densités à 0 (2.6) avec `effectifs` ? À voir avec la personne qui suit la population ; Mayotte 2012 et 2013 : densité à 0, population INSEE manquante ? Le total France de ces deux années compte-t-il les médecins de Mayotte sans ses habitants ? (non vérifié) ; cohérence des totaux non vérifiée sur 2012 à 2025 ; un médecin à plusieurs activités est compté une fois, à son activité la plus récente (à voir avec `nombre_d_activites`) ; quels médecins compter pour la carte (tous les médecins ou une partie, par exemple les généralistes libéraux) et est-ce que ce choix change la carte (à décider avec l'équipe) ; densités à 0 alors qu'il y a des médecins (2.6) : touchent-elles le niveau département ou seulement les découpages fins ?
    - **Pistes** : candidate pour la carte par département (choix à faire en équipe).
    """)


if __name__ == "__main__":
    app.run()
