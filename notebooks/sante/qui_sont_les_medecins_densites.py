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
    - **Champ** : médecins inscrits à l'Ordre, actifs au 1er janvier, exerçant en France métropolitaine ou dans les DROM (Lisez-moi DREES). Densité = nombre de médecins au 1er janvier pour 100 000 habitants, population estimée par l'INSEE au 1er janvier de la même année, toujours la population totale (même pour les pédiatres ou les gynécologues). Les densités sont recalculées chaque année avec les dernières estimations de l'INSEE
    """)


@app.cell
def _():
    # marimo pour le notebook, polars pour lire et manipuler les tableaux
    import marimo as mo
    import polars as pl

    # selectors permet de choisir des colonnes par type (ex. toutes les colonnes de nombres)
    import polars.selectors as cs

    return cs, mo, pl


@app.cell
def _(mo, pl):
    # À ADAPTER : nom du dossier de la table (dans data/dev/lake/sante)
    dossier_table = "medecins_rpps_2012_2026_densites"

    # Chemin vers le lake, à partir du dossier du notebook
    chemin_lake = mo.notebook_dir() / "../../data/dev/lake/sante"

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
            mo.md(f"**Dimensions** : {table.height:,} lignes × {table.width} colonnes"),
            # Tableau avec une ligne par colonne : son nom et son type
            mo.ui.table(
                [
                    {"colonne": nom, "type": str(type_)}
                    for nom, type_ in table.schema.items()
                ],
                page_size=10,
                selection=None,
            ),
            # Aperçu des 10 premières lignes
            table.head(10),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : 301 320 lignes × 23 colonnes, exactement le même nombre de lignes et les mêmes 8 colonnes de découpage que `effectifs`. Types corrects : texte pour les 8 colonnes de découpage, nombres à virgule pour les 15 colonnes de densité.

    ### 2.2 Complétude
    """)


@app.cell
def _(pl, table):
    # Résumé de chaque colonne : nombre de valeurs, valeurs vides (null_count), min, max, moyenne
    # Les nombres à virgule sont arrondis à 1 chiffre pour être lisibles
    table.describe().with_columns(pl.col(pl.Float64).round(1))


@app.cell
def _(pl, table):
    # Nombre de valeurs différentes dans chaque colonne
    table.select(pl.all().n_unique())


@app.cell
def _(cs, table):
    # Part des valeurs égales à 0 (en %) : nombre de zéros / nombre total de cases de nombres
    valeurs = table.select(cs.numeric())
    nb_zeros = (valeurs == 0).sum().sum_horizontal()[0]
    nb_cases = valeurs.height * valeurs.width
    round(nb_zeros / nb_cases * 100, 1)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune case vide. Densités de 0 à 970,21 (Paris en 2026), arrondies à 2 chiffres après la virgule. 26,3 % des densités valent 0. Presque tous sont de vrais zéros, déjà présents dans la table `effectifs` (26 % de zéros, voir le notebook `qui_sont_les_medecins.py`) ; le reste vient de l'arrondi (voir 2.6).

    ### 2.3 Fiche d'identité des colonnes
    """)


@app.cell
def _(mo, pl, table):
    # Tableau avec une ligne par colonne de la table
    mo.ui.table(
        [
            {
                "colonne": c,
                "nb de valeurs": table[c].n_unique(),
                "min": str(table[c].min()),
                "max": str(table[c].max()),
                # Liste des valeurs, seulement pour les colonnes texte qui en ont 20 ou moins
                # (sinon la liste serait trop longue à lire)
                "valeurs": ", ".join(table[c].drop_nulls().unique().sort())
                if table[c].dtype == pl.String and table[c].n_unique() <= 20
                else "",
            }
            for c in table.columns
        ],
        page_size=25,
        selection=None,
    )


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
def _(cs, table):
    # Nombre de valeurs négatives dans chaque colonne de nombres (on attend 0)
    table.select((cs.numeric() < 0).sum())


@app.cell
def _(cle, mo, pl, table):
    # Vérifier qu'une ligne de total est bien égale à la somme du détail.
    # Le contrôle est écrit une fois dans une fonction, puis appliqué à chaque colonne.
    colonne_valeur = "densite_2026"

    # Propre à cette table : les densités sont arrondies à 2 chiffres après la virgule.
    # Chaque arrondi peut décaler une valeur de 0,005 au plus. On accepte donc un écart
    # jusqu'à 0,005 × (nombre de lignes de détail + 1 ligne de total).
    def controle_total(colonne_testee, valeur_total, lignes):
        # Les autres colonnes de la clé servent à associer chaque total à son détail
        autres_colonnes = [c for c in cle if c != colonne_testee]

        # D'un côté, les lignes de total
        totaux = lignes.filter(pl.col(colonne_testee) == valeur_total).select(
            autres_colonnes + [colonne_valeur]
        )
        # De l'autre, la somme des lignes de détail, et le nombre de lignes de détail
        sommes = (
            lignes.filter(pl.col(colonne_testee) != valeur_total)
            .group_by(autres_colonnes)
            .agg(
                pl.col(colonne_valeur).sum().alias("somme_detail"),
                pl.len().alias("nb_detail"),
            )
        )
        # On met les deux côte à côte et on calcule l'écart (sans signe)
        comparaison = totaux.join(sommes, on=autres_colonnes).with_columns(
            ecart=(pl.col(colonne_valeur) - pl.col("somme_detail")).abs()
        )
        # On garde seulement les écarts plus grands que ce que l'arrondi explique
        ecarts_arrondi = comparaison.filter(
            pl.col("ecart") > 0.005 * (pl.col("nb_detail") + 1)
        )
        return f"| {colonne_testee} | {valeur_total} | {comparaison.height:,} | **{ecarts_arrondi.height:,}** |"

    # Pour specialites_agregees, on garde seulement les lignes « toutes spécialités »
    # (specialites = 00-Ensemble), sinon on mélangerait les deux niveaux de spécialité
    lignes_toutes_specialites = table.filter(pl.col("specialites") == "00-Ensemble")

    mo.md(
        "| Colonne | Valeur de total | Combinaisons comparées | Écarts au-delà de l'arrondi |\n"
        "|---|---|---|---|\n"
        + controle_total("sexe", "0-Ensemble", table)
        + "\n"
        + controle_total("tranche_age", "00-Ensemble", table)
        + "\n"
        + controle_total("exercice", "0-Ensemble", table)
        + "\n"
        + controle_total("specialites", "00-Ensemble", table)
        + "\n"
        + controle_total(
            "specialites_agregees", "00-Ensemble", lignes_toutes_specialites
        )
        + "\n"
        + controle_total("departement", "000-Ensemble", table)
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
def _(cs, mo, pl, table):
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
        ligne_total.select(cs.numeric())
        .unpivot(variable_name="annee", value_name="valeur")
        .with_columns(variation=pl.col("valeur").diff())
    )
    mo.ui.table(evolution, page_size=20, selection=None)
    return (evolution,)


@app.cell
def _(chemin_lake, cle, mo, pl, table):
    # Propre à cette table : la comparer avec la table effectifs, qui a la même clé.
    # Densité = effectif / population × 100 000, donc population = effectif / densité × 100 000.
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
            pl.col("effectif_2026") / pl.col("densite_2026") * 100_000
        ).round(0),
    )

    mo.vstack(
        [
            mo.md(f"""
    - Lignes de densites : **{table.height:,}** ; lignes de effectifs : **{effectifs.height:,}** ; lignes retrouvées dans les deux : **{densites_et_effectifs.height:,}**
    - Densité 2026 à 0 avec au moins un médecin : **{densite_zero.height:,}** lignes (effectif le plus grand : **{densite_zero["effectif_2026"].max()}**)
    """),
            mo.ui.table(population, page_size=10, selection=None),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** :
    - France entière : 331,0 en 2012, 350,6 en 2026. Baisse en 2019 (-1,3) : cette année-là, les effectifs ne bougent presque pas (+18, voir le notebook `qui_sont_les_medecins.py`) alors que la population augmente ; légères baisses en 2021 et 2022 ; hausse plus forte de 2024 à 2026.
    - Chaque ligne de `densites` a sa ligne dans `effectifs` (301 320 sur 301 320).
    - Arrondi : 962 lignes ont une densité de 0 en 2026 alors qu'il y a des médecins (jusqu'à 22).
    - Population retrouvée : 69,1 millions d'habitants pour la France entière en 2026.
    - Mayotte : densité de 0 en 2012 et 2013 alors qu'il y a des médecins (164 en 2012). Probablement pas d'estimation de population INSEE pour Mayotte ces années-là (à vérifier).
    - `99-COM ou etranger` : une seule ligne qui mélange les COM et l'étranger, sans détail par territoire. Densité à 0 en 2012 et en 2026 (22 médecins en 2026, pas de population de référence). Le Lisez-moi limite le champ à la métropole et aux DROM : les COM ne sont pas couverts par cette table.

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

    - **Verdict** : table fiable (0 case vide, 0 doublon, totaux cohérents aux arrondis près, même clé que `effectifs`). Elle apporte ce que `effectifs` n'a pas : la densité calculée par la DREES avec la population INSEE, prête à l'emploi. Utile pour la carte de « où sont-ils ? », pour la métropole et les DROM.
    - **Pièges** : on ne peut pas additionner les densités de plusieurs territoires, chacun a sa population (2.5) ; densités arrondies à 2 chiffres, certaines valent 0 alors qu'il y a des médecins (2.6) ; densité calculée sur toute la population, même pour les pédiatres ou les gynécologues (Lisez-moi) ; le médecin est compté là où il travaille, pas là où vivent ses patients (Lisez-moi) ; la DREES recalcule les densités à chaque publication, elles peuvent donc différer des chiffres publiés les années précédentes (Lisez-moi).
    - **Nettoyages** : séparer code et libellé ; codes département sur 3 caractères à ramener au code INSEE ; écarter `99-COM ou etranger` (hors du périmètre de la DV1) ; Mayotte 2012 et 2013 à 0 à traiter comme une valeur manquante.
    - **Questions ouvertes** : densité France entière publiée par la DREES (partie 3, à trouver) ; population : quelle estimation INSEE la DREES utilise-t-elle, et faut-il recalculer les densités à 0 (2.6) avec `effectifs` ? À voir avec la personne qui suit la population ; Mayotte 2012 et 2013 : densité à 0, population INSEE manquante ? Le total France de ces deux années compte-t-il les médecins de Mayotte sans ses habitants ? (non vérifié) ; cohérence des totaux non vérifiée sur 2012 à 2025 ; un médecin à plusieurs activités est compté une fois, à son activité la plus récente (à voir avec `nombre_d_activites`) ; quels médecins compter pour la carte (tous les médecins ou une partie, par exemple les généralistes libéraux) et est-ce que ce choix change la carte (à décider avec l'équipe) ; densités à 0 alors qu'il y a des médecins (2.6) : touchent-elles le niveau département ou seulement les découpages fins ?
    - **Pistes** : candidate pour la carte par département (choix à faire en équipe).
    """)


if __name__ == "__main__":
    app.run()
