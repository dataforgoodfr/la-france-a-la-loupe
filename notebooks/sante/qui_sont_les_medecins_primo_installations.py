import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [DV1] Exploration de la table primo-installations en médecine générale (Issue #121)

    ## 1. Présentation

    - **Source** : Assurance Maladie (SNDS), Accès aux soins : primo-installations en médecine générale par territoire (département, région) - par année
    - **Lien** : https://data.ameli.fr/explore/assets/primo-installes-medgen-annuelle/
    - **Table** : primo_installes_medgen_annuelle.parquet (téléchargé à la main, hors pipeline)
    - **Champ** : médecins généralistes libéraux qui s'installent pour la première fois en cabinet, hors médecins à expertise particulière, France métropolitaine et DROM, au 31 décembre de chaque année
    - **Licence** : ODbL (Open Database License)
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
    # Fichier téléchargé à la main depuis data.ameli.fr (format Parquet), hors pipeline
    chemin_fichier = (
        mo.notebook_dir()
        / "../../data/dev/ameli/primo_installes_medgen_annuelle.parquet"
    )

    # Lecture du fichier dans un tableau
    table = pl.read_parquet(chemin_fichier)
    return (table,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Profilage

    ### 2.1 Structure
    """)


@app.cell
def _(mo, pl, table):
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
            # Les nombres à virgule sont arrondis à 1 chiffre pour être lisibles
            table.head(10).with_columns(pl.col(pl.Float64).round(1)),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : 1 680 lignes × 9 colonnes, conforme à la page source. `annee` et `taux_evolution_annuel` sont en texte ; le taux existe aussi en nombre (`taux_evolution_annuel_integer`).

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
def _(cs, mo, pl, table):
    # Zéros par colonne de nombres : nombre, puis part (en %)
    # Chaque colonne a un sens différent (effectif, taux) : on ne les additionne pas
    valeurs = table.select(cs.numeric())
    mo.vstack(
        [
            valeurs.select((pl.all() == 0).sum()),
            valeurs.select(((pl.all() == 0).mean() * 100).round(1)),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : 9 cases vides, toutes dans `taux_evolution_annuel_integer` ; aucune dans les autres colonnes. 14 années (2012-2025), 1 profession, 19 codes région, 102 codes département pour 103 libellés (à expliquer au nettoyage). Zéros : 8 effectifs (0,5 %), 131 taux (7,8 %).

    ### 2.3 Domaine de valeurs des colonnes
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
    **Constat** : années de 2012 à 2025, effectifs de 0 à 2 810. Le min et le max de `taux_evolution_annuel` ne sont pas utilisables (texte, max = « NC ») ; `taux_evolution_annuel_integer` va de -100 à +900.

    ### 2.4 Unicité
    """)


@app.cell
def _(mo, pl, table):
    # La clé : les colonnes qui décrivent une ligne (année et territoire)
    # Écrite à la main : taux_evolution_annuel est en texte mais c'est une valeur, pas un découpage
    cle = ["annee", "region", "departement"]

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
    **Constat** : clé `annee` × `region` × `departement` : aucune ligne en double, aucune clé en double. Une ligne correspond à une année et un territoire.

    ### 2.5 Cohérence
    """)


@app.cell
def _(cs, table):
    # Nombre de valeurs négatives dans chaque colonne de nombres (on attend 0 pour l'effectif ; un taux peut être négatif)
    table.select((cs.numeric() < 0).sum())


@app.cell
def _(mo, pl, table):
    # Vérifier que chaque ligne de total est égale à la somme de son détail
    # Ici les totaux suivent les niveaux de territoire : départements -> région -> France
    departements = table.filter(pl.col("departement") != "999")
    regions = table.filter(
        (pl.col("departement") == "999") & (pl.col("region") != "99")
    )
    france = table.filter(pl.col("region") == "99")

    def controle(totaux, detail, cles):
        # Somme du détail, puis comparaison avec la ligne de total
        sommes = detail.group_by(cles).agg(
            pl.col("effectif_primo_installe").sum().alias("somme_detail")
        )
        comparaison = totaux.join(sommes, on=cles)
        ecarts = comparaison.filter(
            pl.col("effectif_primo_installe") != pl.col("somme_detail")
        )
        return comparaison.height, ecarts.height

    nb_reg, ecarts_reg = controle(regions, departements, ["annee", "region"])
    nb_fr, ecarts_fr = controle(france, regions, ["annee"])

    mo.md(f"""
    | Contrôle | Combinaisons comparées | Écarts |
    |---|---|---|
    | Départements -> région | {nb_reg} | **{ecarts_reg}** |
    | Régions -> France | {nb_fr} | **{ecarts_fr}** |
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : aucune valeur négative pour l'effectif ; 667 taux négatifs, qui correspondent à des baisses par rapport à l'année précédente. Totaux cohérents : la somme des départements est égale à la ligne de total de leur région (département 999) : 252 comparaisons, soit 18 régions × 14 années, 0 écart ; la somme des régions est égale à la ligne France : 14 comparaisons, 0 écart.

    ### 2.6 Évolution
    """)


@app.cell
def _(mo, pl, table):
    # Évolution France entière : la ligne France (region 99), une ligne par année,
    # puis l'écart avec l'année précédente
    evolution = (
        table.filter(pl.col("region") == "99")
        .sort("annee")
        .select(
            "annee",
            "effectif_primo_installe",
            variation=pl.col("effectif_primo_installe").diff(),
        )
    )
    mo.ui.table(evolution, page_size=20, selection=None)
    return (evolution,)


@app.cell
def _(mo, pl, table):
    # Par département : 2025 trié du plus grand au plus petit nombre de primo-installations,
    # puis les lignes où l'effectif vaut 0 (toutes années)
    departements_2025 = (
        table.filter((pl.col("annee") == "2025") & (pl.col("departement") != "999"))
        .select("departement", "libelle_departement", "effectif_primo_installe")
        .sort("effectif_primo_installe", descending=True)
    )
    lignes_a_zero = table.filter(pl.col("effectif_primo_installe") == 0).select(
        "annee", "region", "libelle_region", "departement", "libelle_departement"
    )
    mo.vstack(
        [
            mo.ui.table(departements_2025, page_size=10, selection=None),
            mo.ui.table(lignes_a_zero, page_size=10, selection=None),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : au niveau France, les primo-installations passent de 1 369 en 2012 à 2 810 en 2025 (× 2,05). Elles augmentent presque chaque année, avec trois baisses (2018 : -12, 2021 : -37, 2024 : -231). Deux hausses fortes : +282 en 2017 et +680 en 2025, la plus forte variation de la série. Le saut de 2025 figure aussi dans les chiffres publiés (voir 3. Validation). La publication explique la progression des primo-installations en particulier par le relèvement du nombre de places en faculté de médecine depuis 10 ans, mais n'explique pas séparément la baisse de 2024 ni le saut de 2025, et ne mentionne pas de changement de méthode.

    Par département : en 2025, de 2 à 133 primo-installations selon le département. Sur 2012-2025, 8 lignes à 0, soit 6 couples département × année (Mayotte compte deux lignes : 976 et 999).

    ### 2.7 Conformité
    """)


@app.cell
def _(mo, table):
    # Liste des codes des colonnes géographiques (région, puis département),
    # pour vérifier le format des codes
    mo.vstack(
        [
            mo.ui.table(
                table.select("region", "libelle_region").unique().sort("region"),
                page_size=20,
                selection=None,
            ),
            mo.ui.table(
                table.select("departement").unique().sort("departement"),
                page_size=10,
                selection=None,
            ),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : codes région : 19 codes, un libellé chacun (18 régions + 99 pour FRANCE). Codes département au format INSEE : 2 caractères avec le zéro (01 à 09), Corse en 2A et 2B, DROM en 971 à 974 et 976, plus 999 pour les lignes de total. 102 codes au total, soit le nombre attendu : 96 départements de métropole, 5 DROM et 999.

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
    | Primo-installations France 2025 | 2 810 | 2 810 | [Vie publique, d'après l'Assurance Maladie](https://www.vie-publique.fr/en-bref/303722-acces-aux-soins-hausse-des-installations-de-generalistes-en-2025) |
    | Primo-installations France 2024 | 2 130 | 2 130 | idem |

    ## 4. Utilité pour la DV1

    | Question | Oui / En partie / Non | Pourquoi |
    |---|---|---|
    | Où sont-ils ? | En partie | Donne où s'installent les nouveaux généralistes libéraux, par département et région, de 2012 à 2025. Ne dit pas où sont tous les médecins. |
    | Comment travaillent-ils ? | Non | Tous libéraux par définition du champ ; rien sur la durée de travail ni le type d'établissement. |
    | D'où viennent-ils ? | Non | Aucune colonne sur l'origine ou le diplôme. |

    ## 5. Conclusion

    - **Verdict** : source fiable (aucun doublon, totaux cohérents entre départements, régions et France, codes région et département conformes, chiffres France 2024 et 2025 conformes à la publication). Maille département et région, sur 2012-2025, utilisable pour une carte ou toute autre représentation par territoire. Utilité partielle pour la DV1 : elle répond seulement à « où sont-ils ? », et uniquement pour les nouveaux généralistes libéraux.
    - **Recommandation** : à retenir comme source complémentaire pour « où sont-ils ? » (où s'installent les nouveaux généralistes), pas comme source principale.
    - **Pièges** : lignes de total mêlées au détail (département 999 pour les totaux régionaux, région 99 pour la France), à ne pas additionner avec les départements ; 102 codes département pour 103 libellés, à expliquer au nettoyage ; le champ ne couvre que les généralistes libéraux qui s'installent pour la première fois ; données au 31 décembre, à aligner avec toute source qui a une autre date de référence ; licence ODbL : ce qu'on publie à partir de ces données doit être repartagé sous la même licence.
    - **Nettoyages** : passer `annee` en nombre ; séparer les lignes de total du détail ; utiliser `taux_evolution_annuel_integer` pour les taux.
    - **Questions ouvertes** : valider un chiffre régional publié par l'Assurance Maladie avant de l'utiliser par région ; cause du saut de 2025 (+680) : la publication ne l'explique pas séparément, à garder en tête pour interpréter cette année.
    - **Pistes** : rapporter les primo-installations aux généralistes en exercice ou à la population de chaque département, pour comparer les territoires (sources à croiser) ; si la source est retenue, l'ajouter au pipeline (elle est aujourd'hui téléchargée à la main).
    """)


if __name__ == "__main__":
    app.run()
