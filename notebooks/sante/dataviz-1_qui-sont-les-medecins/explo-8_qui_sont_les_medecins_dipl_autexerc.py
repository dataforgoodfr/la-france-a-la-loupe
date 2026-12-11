import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # [DV1] Exploration du fichier diplômes et autorisations d'exercice de l'Annuaire Santé (Issue #121)

    ## 1. Présentation

    - **Source** : Agence du Numérique en Santé, Annuaire Santé, extractions des données en libre accès des professionnels intervenant dans le système de santé (RPPS), mises à jour chaque jour ou chaque semaine selon l'origine des données (FAQ du DSFT), Licence Ouverte v2.0
    - **Lien** : https://www.data.gouv.fr/datasets/69025e6c73d1f9b79ca3c365
    - **Table** : ps-libreacces-dipl-autexerc.txt, extraction du 10/12/2026 (téléchargé à la main, hors pipeline)
    - **Champ** : diplômes et autorisations d'exercice des professionnels du RPPS, une ligne par diplôme ou autorisation (le fichier contient aussi des sages-femmes, des pharmaciens, des chirurgiens-dentistes)
    """)


@app.cell
def _():
    # marimo pour le notebook, polars pour lire et manipuler les tableaux
    import marimo as mo
    import polars as pl

    return mo, pl


@app.cell
def _(mo, pl):
    # Fichier téléchargé à la main depuis data.gouv.fr, hors pipeline
    chemin_fichier = (
        mo.notebook_dir()
        / "../../../data/dev/annuaire_sante/ps-libreacces-dipl-autexerc.txt"
    )

    # Fichier texte avec le séparateur |, toutes les colonnes lues en texte
    # (infer_schema_length=0) pour ne pas perdre de zéros au début des codes
    table = pl.read_csv(
        chemin_fichier, separator="|", infer_schema_length=0, quote_char=None
    )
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
    **Constat** : 2266245 lignes, 13 colonnes, toutes lues en texte. Une ligne est un diplôme ou une autorisation d'un professionnel, pas un professionnel : une personne a plusieurs lignes. Conclusion : pour compter des médecins, il faudra compter des identifiants PP différents et non des lignes.

    ### 2.2 Complétude
    """)


@app.cell
def _(pl, table):
    # Pour chaque colonne : nombre de valeurs vides (null_count) et part en %
    table.select(
        pl.all().null_count().name.suffix(" (nb)"),
    ).transpose(include_header=True, column_names=["valeurs vides"]).with_columns(
        part=(pl.col("valeurs vides") / table.height * 100).round(1)
    )


@app.cell
def _(pl, table):
    # Nombre de lignes pour chaque cas : diplôme renseigné ou non, autorisation renseignée ou non
    table.select(
        diplome_renseigne=pl.col("Code diplôme obtenu").is_not_null(),
        autorisation_renseignee=pl.col("Code type autorisation").is_not_null(),
    ).group_by("diplome_renseigne", "autorisation_renseignee").len().sort(
        "diplome_renseigne", "autorisation_renseignee"
    )


@app.cell
def _(mo, pl, table):
    # Nombre de lignes où un seul des deux champs (type de diplôme, code diplôme) est vide
    _ecart = table.filter(
        pl.col("Code type diplôme obtenu").is_null()
        != pl.col("Code diplôme obtenu").is_null()
    )
    mo.md(f"Lignes avec un seul des deux champs vide : **{_ecart.height}**")


@app.cell
def _(pl, table):
    # Pour ces lignes : quel champ est vide
    table.filter(
        pl.col("Code type diplôme obtenu").is_null()
        != pl.col("Code diplôme obtenu").is_null()
    ).select(
        type_diplome_vide=pl.col("Code type diplôme obtenu").is_null(),
        code_diplome_vide=pl.col("Code diplôme obtenu").is_null(),
    ).group_by("type_diplome_vide", "code_diplome_vide").len()


@app.cell
def _(pl, table):
    # Pour ces lignes : les 10 codes de diplôme les plus fréquents
    table.filter(
        pl.col("Code type diplôme obtenu").is_null()
        != pl.col("Code diplôme obtenu").is_null()
    ).group_by("Code diplôme obtenu", "Libellé diplôme obtenu").len().sort(
        "len", descending=True
    ).head(10)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : Identité complète (0 % de vide). Chaque ligne porte soit un diplôme (2184452 lignes), soit une autorisation (81793 lignes), jamais les deux ni aucun des deux. 1366 lignes ont un code de diplôme mais pas de type de diplôme (jamais l'inverse) : parmi les 10 codes les plus fréquents, tous sont de la famille AUT, des diplômes étrangers. La discipline d'autorisation est vide à 100 %. Conclusion : on peut compter des personnes. La discipline est inutilisable. Pour l'origine du diplôme, il faut s'appuyer sur le code du diplôme, car le type est parfois vide.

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


@app.cell
def _(mo, pl, table):
    # Les types de diplôme en entier, avec le nombre de lignes et de professionnels
    mo.ui.table(
        table.group_by("Code type diplôme obtenu", "Libellé type diplôme obtenu")
        .agg(
            lignes=pl.len(),
            professionnels=pl.col("Identifiant PP").n_unique(),
        )
        .sort("lignes", descending=True),
        page_size=20,
        selection=None,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : Type d'identifiant PP : une seule valeur (8). 1820509 identifiants PP différents. 13 types de diplôme plus le vide (83159 lignes) : DE, diplôme d'État français (1340798 lignes), AU, autre type de diplôme (396857), DES (161368), DEEE, diplôme d'un pays de l'UE ou de l'EEE (91700), puis CES, DU, CAPA, DEES, DESC1, DESC2, ATT, FST et D2C (1 ligne). 731 codes de diplôme et 35 types d'autorisation, de AM00 à AMGP. Discipline d'autorisation sans aucune valeur. Conclusion : le fichier contient toutes les professions de santé, il faudra isoler les médecins. Les types de diplôme DE, DEEE et AU séparent déjà France, UE ou EEE et autre, ce qui sert à « d'où viennent-ils ? ». À nettoyer : un libellé de diplôme réduit à « . » et des libellés qui se terminent par des espaces.

    ### 2.4 Unicité
    """)


@app.cell
def _(mo, table):
    # La clé écrite à la main : un professionnel, un diplôme, une autorisation
    cle = [
        "Identifiant PP",
        "Code diplôme obtenu",
        "Code type autorisation",
        "Code discipline autorisation",
    ]

    # Une ligne en double = deux lignes identiques ; une clé en double = deux lignes
    # qui décrivent la même chose (mêmes valeurs dans toutes les colonnes de la clé)
    mo.md(f"""
    - Clé : {cle}
    - Lignes en double : **{table.is_duplicated().sum()}**
    - Clés en double : **{table.select(cle).is_duplicated().sum()}**
    - Professionnels différents (Identifiant PP) : **{table["Identifiant PP"].n_unique()}**
    """)


@app.cell
def _(mo, table):
    # Les lignes dont la clé est en double, rangées par clé pour voir ce qui les distingue
    _cle = [
        "Identifiant PP",
        "Code diplôme obtenu",
        "Code type autorisation",
        "Code discipline autorisation",
    ]
    mo.ui.table(
        table.filter(table.select(_cle).is_duplicated()).sort(_cle),
        page_size=50,
        selection=None,
    )


@app.cell
def _(pl, table):
    # Dans les lignes à clé en double : pour chaque colonne hors clé, dans combien de groupes
    # de clés les lignes ont des valeurs différentes
    _cle = [
        "Identifiant PP",
        "Code diplôme obtenu",
        "Code type autorisation",
        "Code discipline autorisation",
    ]
    _doublons = table.filter(table.select(_cle).is_duplicated())
    _lignes = []
    for _colonne in table.columns:
        if _colonne not in _cle:
            _groupes = (
                _doublons.group_by(_cle)
                .agg(valeurs_differentes=pl.col(_colonne).n_unique())
                .filter(pl.col("valeurs_differentes") > 1)
            )
            _lignes.append(
                {"colonne": _colonne, "groupes où elle diffère": _groupes.height}
            )
    pl.DataFrame(_lignes)


@app.cell
def _(mo, pl, table):
    # Identifiants PP qui apparaissent avec plusieurs noms d'exercice (comparaison exacte), avec leurs noms
    _noms = (
        table.group_by("Identifiant PP")
        .agg(
            nb_noms=pl.col("Nom d'exercice").n_unique(),
            noms=pl.col("Nom d'exercice").unique().sort(),
        )
        .filter(pl.col("nb_noms") > 1)
    )
    mo.vstack(
        [
            mo.md(
                f"Identifiants PP avec plusieurs noms d'exercice : **{_noms.height}**"
            ),
            mo.ui.table(_noms, page_size=20, selection=None),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : Aucune ligne strictement identique. Mais 46 lignes sont des doublons de fait, pour 14 identifiants PP qui ont plusieurs noms d'exercice : 23 paires de 2 lignes ont la même clé (identifiant PP, code diplôme, code type autorisation, code discipline) et ne diffèrent que par le nom d'exercice (même nom écrit autrement, nom court et nom complet, ou autre nom). Il y a 1820509 identifiants PP pour 2266245 lignes. Conclusion : l'impact est négligeable (46 lignes sur 2266245). Il faut dédoublonner au nettoyage et compter par identifiant PP, car le nom n'est pas normalisé et ne peut pas servir de clé.

    ### 2.5 Cohérence
    """)


@app.cell
def _(mo, pl, table):
    # L'identification nationale doit être le type d'identifiant suivi de l'identifiant PP
    _ecarts = table.filter(
        pl.col("Identification nationale PP")
        != pl.col("Type d'identifiant PP") + pl.col("Identifiant PP")
    )
    mo.md(
        f"Lignes où l'identification nationale ne correspond pas : **{_ecarts.height}**"
    )


@app.cell
def _(pl, table):
    # Un code doit correspondre à un seul libellé : nombre de codes, puis de couples code + libellé
    _lignes = []
    for _code, _libelle in [
        ("Code type diplôme obtenu", "Libellé type diplôme obtenu"),
        ("Code diplôme obtenu", "Libellé diplôme obtenu"),
        ("Code type autorisation", "Libellé type autorisation"),
        ("Code discipline autorisation", "Libellé discipline autorisation"),
    ]:
        _lignes.append(
            {
                "code": _code,
                "nb de codes": table[_code].n_unique(),
                "nb de couples (code + libellé)": table.select(
                    _code, _libelle
                ).n_unique(),
            }
        )
    pl.DataFrame(_lignes)


@app.cell
def _(mo, pl, table):
    # Libellés de diplôme portés par plusieurs codes, avec la liste de ces codes
    mo.ui.table(
        table.drop_nulls("Code diplôme obtenu")
        .group_by("Libellé diplôme obtenu")
        .agg(
            nb_codes=pl.col("Code diplôme obtenu").n_unique(),
            codes=pl.col("Code diplôme obtenu").unique().sort(),
        )
        .filter(pl.col("nb_codes") > 1)
        .sort("nb_codes", descending=True),
        page_size=20,
        selection=None,
    )


@app.cell
def _(mo, pl, table):
    # Codes de diplôme qui ont plusieurs types de diplôme différents (valeurs vides mises de côté)
    _plusieurs_types = (
        table.drop_nulls(["Code diplôme obtenu", "Code type diplôme obtenu"])
        .group_by("Code diplôme obtenu")
        .agg(
            nb_types=pl.col("Code type diplôme obtenu").n_unique(),
            types=pl.col("Code type diplôme obtenu").unique().sort(),
        )
        .filter(pl.col("nb_types") > 1)
    )
    mo.vstack(
        [
            mo.md(
                f"Codes de diplôme avec plusieurs types : **{_plusieurs_types.height}**"
            ),
            _plusieurs_types.head(10),
        ]
    )


@app.cell
def _(pl, table):
    # Pour chaque colonne : nombre de valeurs avec des espaces au début ou à la fin
    # (seulement les colonnes concernées)
    _lignes = []
    for _colonne in table.columns:
        _nb = table.filter(
            pl.col(_colonne) != pl.col(_colonne).str.strip_chars()
        ).height
        _lignes.append({"colonne": _colonne, "valeurs avec espaces": _nb})
    pl.DataFrame(_lignes).filter(pl.col("valeurs avec espaces") > 0)


@app.cell
def _(mo, pl, table):
    # Libellés de diplôme de 2 caractères ou moins
    mo.ui.table(
        table.filter(pl.col("Libellé diplôme obtenu").str.len_chars() <= 2)
        .group_by("Code diplôme obtenu", "Libellé diplôme obtenu")
        .len()
        .sort("len", descending=True),
        page_size=10,
        selection=None,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : L'identification nationale est toujours le type d'identifiant suivi de l'identifiant PP (0 écart). Un code a toujours le même libellé, et un code de diplôme reste dans le même type de diplôme. Trois défauts : deux libellés sont portés par deux codes chacun (« DES Biologie médicale » par DSM03 et DSP04, « Dip éq pays hors EEE Chir-Dent » par AUT744 et AUT745), des libellés ont des espaces au début ou à la fin (type de diplôme : 1340798 lignes, diplôme : 112293), et un libellé se réduit à un point (AUT449, 1 ligne). Conclusion : on peut s'appuyer sur les codes, pas sur les libellés. À nettoyer : retirer les espaces des libellés.

    ### 2.6 Conformité
    """)


@app.cell
def _(pl, table):
    # Longueur de l'identifiant PP, pour vérifier son format
    table.select(longueur=pl.col("Identifiant PP").str.len_chars()).group_by(
        "longueur"
    ).len().sort("longueur")


@app.cell
def _(mo, pl, table):
    # Nombre de lignes où l'identifiant PP n'est pas 11 chiffres exactement
    _ecarts = table.filter(~pl.col("Identifiant PP").str.contains(r"^[0-9]{11}$"))
    mo.md(f"Identifiant PP qui n'est pas 11 chiffres : **{_ecarts.height}**")


@app.cell
def _(mo, pl, table):
    # Nombre de lignes où l'identification nationale n'est pas 12 chiffres exactement
    _ecarts = table.filter(
        ~pl.col("Identification nationale PP").str.contains(r"^[0-9]{12}$")
    )
    mo.md(
        f"Identification nationale PP qui n'est pas 12 chiffres : **{_ecarts.height}**"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : Identifiant PP : 11 chiffres sur toutes les lignes (0 exception), conforme au numéro RPPS (ANS : 11 chiffres commençant par un 1). Identification nationale PP : 12 chiffres sur toutes les lignes (0 exception), soit un 8 suivi du numéro RPPS (ANS). Conclusion : les identifiants sont au bon format et utilisables tels quels, pour compter les professionnels et pour joindre ce fichier à l'autre fichier de l'Annuaire. Cela ne prouve pas que chaque numéro existe ni qu'il désigne la bonne personne.

    ### 2.7 Origine du diplôme et types d'autorisation
    """)


@app.cell
def _(mo, pl, table):
    # Nombre de professionnels différents pour chaque type d'autorisation
    mo.ui.table(
        table.group_by("Code type autorisation", "Libellé type autorisation")
        .agg(professionnels=pl.col("Identifiant PP").n_unique())
        .sort("professionnels", descending=True),
        page_size=15,
        selection=None,
    )


@app.cell
def _(mo, pl, table):
    # Nombre de professionnels différents pour chaque diplôme dont le libellé contient « hors EEE »
    # (le code AUT031 est le diplôme équivalent hors EEE pour la profession de médecin)
    mo.ui.table(
        table.filter(pl.col("Libellé diplôme obtenu").str.contains("hors EEE"))
        .group_by("Code diplôme obtenu", "Libellé diplôme obtenu")
        .agg(professionnels=pl.col("Identifiant PP").n_unique())
        .sort("professionnels", descending=True),
        page_size=15,
        selection=None,
    )


@app.cell
def _(pl, table):
    # Professionnels différents pour chaque origine de diplôme de médecin :
    # AUT031 (équivalent d'un pays hors EEE, profession médecin),
    # DE80 (équivalent d'un pays de l'EEE, profession médecin),
    # DE05 (diplôme d'État français de docteur en médecine)
    table.filter(
        pl.col("Code diplôme obtenu").is_in(["AUT031", "DE80", "DE05"])
    ).group_by("Code diplôme obtenu", "Libellé diplôme obtenu").agg(
        professionnels=pl.col("Identifiant PP").n_unique()
    ).sort("professionnels", descending=True)


@app.cell
def _(mo, pl, table):
    # Part des diplômes hors EEE (AUT031) parmi les professionnels qui ont l'un des trois codes
    _france = table.filter(pl.col("Code diplôme obtenu") == "DE05")[
        "Identifiant PP"
    ].n_unique()
    _eee = table.filter(pl.col("Code diplôme obtenu") == "DE80")[
        "Identifiant PP"
    ].n_unique()
    _hors_eee = table.filter(pl.col("Code diplôme obtenu") == "AUT031")[
        "Identifiant PP"
    ].n_unique()
    _part = _hors_eee / (_france + _eee + _hors_eee) * 100
    mo.md(f"Part de AUT031 parmi DE05, DE80 et AUT031 : **{_part:.1f} %**")


@app.cell
def _(pl, table):
    # Une même personne peut-elle avoir plusieurs origines de diplôme ?
    # Pour chaque professionnel : a-t-il DE05 (France), DE80 (EEE), AUT031 (hors EEE) ?
    # Puis nombre de professionnels pour chaque combinaison (sans les professionnels qui n'ont aucun des trois)
    table.group_by("Identifiant PP").agg(
        france=(pl.col("Code diplôme obtenu") == "DE05").any(),
        eee=(pl.col("Code diplôme obtenu") == "DE80").any(),
        hors_eee=(pl.col("Code diplôme obtenu") == "AUT031").any(),
    ).filter(pl.col("france") | pl.col("eee") | pl.col("hors_eee")).group_by(
        "france", "eee", "hors_eee"
    ).len().sort("len", descending=True)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Constat** : Le fichier donne l'origine du diplôme par trois codes de médecin : diplôme français de docteur en médecine (DE05, 312321 professionnels), diplôme équivalent d'un pays de l'EEE (DE80, 15615) et diplôme équivalent d'un pays hors EEE (AUT031, 25473). Une personne a presque toujours une seule origine : seulement 71 ont la France et une autre origine, 8 ont l'EEE et le hors EEE. Les autres diplômes « hors EEE » concernent d'autres professions (chirurgien-dentiste, sage-femme, infirmier). Les autorisations couvrent aussi des psychologues, des ostéopathes et des psychothérapeutes. Conclusion : pour « d'où viennent-ils ? », le fichier permet de séparer France, EEE et hors EEE. Il indique l'origine du diplôme, pas la nationalité.

    ## 3. Validation
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | Indicateur | Ce notebook | Chiffre publié | Source |
    |---|---|---|---|
    | Part des diplômes hors UE | 7,2 % (AUT031 parmi DE05, DE80 et AUT031, tous inscrits) | 9,2 % des 205214 médecins en activité régulière au 01/01/2026 (soit environ 18900, calcul à partir du pourcentage publié) | Cnom, Atlas de la démographie médicale 2026, tome 1, chapitre sur l'activité régulière (Figure 20) |

    **Constat** : le Cnom ne publie pas de nombre exact de médecins hors UE en activité régulière, seulement 9,2 %. Le 17451 noté auparavant est introuvable dans l'Atlas 2026 : il ne doit pas être cité. Les deux chiffres ne se comparent pas strictement : le fichier compte tous les médecins inscrits avec une autorisation d'exercice, le Cnom compte les médecins en activité régulière. Conclusion : 7,2 % contre 9,2 %, un écart de 2 points entre deux populations différentes, donc un ordre de grandeur cohérent, mais on ne peut pas valider le 25473 avec ce fichier seul. Pour comparer, il faut joindre l'autre fichier de l'Annuaire (Personne_activite), qui donne la profession et le mode d'exercice.

    ## 4. Utilité pour la DV1

    | Question | Oui / En partie / Non | Pourquoi |
    |---|---|---|
    | Où sont-ils ? | Non | Aucun lieu dans ce fichier. Le lieu (code commune) est dans Personne_activite. |
    | Comment travaillent-ils ? | Non | Aucun mode d'exercice ni structure ici, et aucune durée de travail. Les types d'autorisation ne décrivent pas le travail. |
    | D'où viennent-ils ? | Oui | Les codes de diplôme séparent France (DE05), EEE (DE80) et hors EEE (AUT031). C'est l'origine du diplôme, pas la nationalité. Les médecins hors UE en procédure d'autorisation ne sont pas dans le RPPS (FAQ du DSFT). |

    ## 5. Conclusion

    - **Verdict** : source utile pour « d'où viennent-ils ? » (origine du diplôme), à condition de la joindre à Personne_activite pour isoler les médecins et les localiser. Seule, elle ne répond ni à « où sont-ils ? » ni à « comment travaillent-ils ? ».
    - **Pièges** : le fichier contient toutes les professions de santé ; une personne a plusieurs lignes (compter par identifiant PP, jamais par ligne) ; le nom d'exercice n'est pas normalisé ; c'est une photo à la date d'extraction, sans historique ; les médecins hors UE en procédure sont absents ; l'origine du diplôme n'est pas la nationalité.
    - **Nettoyages** : dédoublonner les 46 lignes à clé en double, retirer les espaces en trop des libellés, ignorer la discipline d'autorisation (vide), traiter le libellé « . » (AUT449) et le libellé mal encodé (AUT584).
    - **Questions ouvertes** : une même personne peut-elle avoir deux identifiants PP ? Comment isoler les médecins avec la profession de Personne_activite ? Que dit le type d'autorisation AM01 (plein exercice) sur les diplômés hors UE ?
    - **Pistes** : joindre Personne_activite (profession, code commune, mode d'exercice, structure) et SavoirFaire (spécialités) par l'identifiant PP.
    """)


if __name__ == "__main__":
    app.run()
