# Trouble shooting

## uv sync: The current project's supported Python range (>=3.15) is not compatible with some of the required packages Python requirement

Problème :

```
$ uv sync
[...]
The current project's supported Python range (>=3.15) is not compatible with some of the required packages Python requirement:
  - dlt requires Python <3.15,>=3.10, so it will not be installable for Python >=3.15
  - dlt requires Python <3.15,>=3.10, so it will not be installable for Python >=3.15
  - dlt requires Python <3.15,>=3.10, so it will not be installable for Python >=3.15
  - dlt requires Python <3.15,>=3.10, so it will not be installable for Python >=3.15
  - dlt requires Python <3.15,>=3.10, so it will not be installable for Python >=3.15
  - dlt requires Python <3.15,>=3.10, so it will not be installable for Python >=3.15
  - dlt requires Python <3.15,>=3.10, so it will not be installable for Python >=3.15

Because no versions of dlt match >1.31.0,!=1.32.0,!=1.33.0a0,!=1.33.0a1,!=1.33.0a2,!=1.33.0a3,!=1.33.0a4
 and dlt[filesystem] (1.33.0a0) requires Python <3.15,>=3.10, dlt is forbidden.
And because dlt[filesystem] (1.33.0a1) requires Python <3.15,>=3.10, dlt is forbidden.
And because dlt[filesystem] (1.33.0a2) requires Python <3.15,>=3.10
 and dlt[filesystem] (1.33.0a3) requires Python <3.15,>=3.10, dlt is forbidden.
And because dlt[filesystem] (1.33.0a4) requires Python <3.15,>=3.10
 and dlt[filesystem] (1.31.0) requires Python <3.15,>=3.10, dlt is forbidden.
So, because dlt[filesystem] (1.32.0) requires Python <3.15,>=3.10
 and 15-la-france-en-cartes depends on dlt[filesystem] (>=1.31.0), version solving failed.

  * Check your dependencies Python requirement: The Python requirement can be specified via the `python` or `markers` properties

    For dlt, a possible solution would be to set the `python` property to "<empty>"
For dlt, a possible solution would be to set the `python` property to "<empty>"
For dlt, a possible solution would be to set the `python` property to "<empty>"
For dlt, a possible solution would be to set the `python` property to "<empty>"
For dlt, a possible solution would be to set the `python` property to "<empty>"
For dlt, a possible solution would be to set the `python` property to "<empty>"
For dlt, a possible solution would be to set the `python` property to "<empty>"

    https://python-poetry.org/docs/dependency-specification/#python-restricted-dependencies,
    https://python-poetry.org/docs/dependency-specification/#using-environment-markers

[...]
```

Solution :

Ouvrir le fichier `pyproject.toml` et changer la ligne :

```
requires-python = ">=3.12"
```

en :

```
requires-python = ">=3.12,<3.15"
```

Supprimer `uv.lock` et relancer la synchronisation des packages :

```
rm uv.lock
uv sync
```

## uv sync: Error: The current project could not be installed: No file/folder found for package 15-la-france-en-cartes

Problème :

```
$ uv sync
[...]
Installing the current project: 15_la_france_en_cartes (0.1.0)
Error: The current project could not be installed: No file/folder found for package 15-la-france-en-cartes
If you do not want to install the current project use --no-root.
If you want to use Poetry only for dependency management but not for packaging, you can disable package mode by setting package-mode = false in your pyproject.toml file.
If you did intend to install the current project, you may need to set `packages` in your pyproject.toml file.

[...]
```

Solution :

Ouvrir le fichier `pyproject.toml` et ajouter cette section (à la fin par exemple) :

```
[tool.poetry]
package-mode = false
```

Supprimer `uv.lock` et relancer la synchronisation des packages :

```
rm uv.lock
uv sync
```

## just run: RuntimeWarning: Missing required CPU features

Problème :

```
$ just run
[...]
RuntimeWarning: Missing required CPU features.
The following required CPU features were not detected:
avx2, fma, bmi1, bmi2, lzcnt, movbe
[...]
```

Solution :

Remplacer :

- polars            2.0.0
- polars-runtime-32 2.0.0

Par :

- polars[rtcompat]  1.33.1

```
uv pip uninstall polars
uv pip uninstall polars-runtime-32
uv pip install polars[rtcompat]
```

## just run: dbt expects 1 package(s) based on packages specified in packages.yml

Problème :

```
$ just run
[...]
dbt expects 1 package(s) based on packages specified in packages.yml, but found only 0 package(s) installed in dbt_packages.
[...]
```

Solution :

Installer la package manquant :

```
cd dbt/lfe4
dbt deps
cd ../..
```

## uv run pipelines/run.py run build_database: error: Failed to build cryptography==50.0.2

Ce problème est peut-être spécifique à Mac.

Problème :

```
$ uv run pipelines/run.py run build_database
error: Failed to build cryptography==50.0.2
 cause: The build backend returned an error
 cause: Call to maturin.build_wheel failed (exit status: 1)
[...]
hint: cryptography (v50.0.2) was included because 15-la-france-en-cartes:dev (v0.1.0) depends on marimo[recommended] (v0.25.2) which depends on cryptography
hint: Build failures usually indicate a problem with the package or the build environment
```

Solution :

Installer le package `openssl` (en version 4.x.x) qui contient des dépendances nécessaires :

```
brew install openssl@4
```

Attention : si vous n'avez pas installé Rust sur votre poste, d'autres erreurs s'afficheront.
Installez Rust en utilisant [rustup](https://rustup.rs/).

## marimo: Arrow datatype Extension(ExtensionType {}) not supported by Polars

Problème :

```
thread '<unnamed>' (2764534) panicked at crates/polars-core/src/datatypes/field.rs:280:19:
Arrow datatype Extension(ExtensionType { name: "geoarrow.wkb", inner: Binary, metadata: Some("{\"crs_type\":\"projjson\",\"crs\":{\"$schema\":\"https://proj.org/schemas/v0.7/projjson.schema.json\",\"type\":\"GeographicCRS\",\"name\":\"WGS 84 (CRS84)\",\"datum_ensemble\":{\"name\":\"World Geodetic System 1984 ensemble\",\"members\":[{\"name\":\"World Geodetic System 1984 (Transit)\",\"id\":{\"authority\":\"EPSG\",\"code\":1166}},{\"name\":\"World Geodetic System 1984 (G730)\",\"id\":{\"authority\":\"EPSG\",\"code\":1152}},{\"name\":\"World Geodetic System 1984 (G873)\",\"id\":{\"authority\":\"EPSG\",\"code\":1153}},{\"name\":\"World Geodetic System 1984 (G1150)\",\"id\":{\"authority\":\"EPSG\",\"code\":1154}},{\"name\":\"World Geodetic System 1984 (G1674)\",\"id\":{\"authority\":\"EPSG\",\"code\":1155}},{\"name\":\"World Geodetic System 1984 (G1762)\",\"id\":{\"authority\":\"EPSG\",\"code\":1156}},{\"name\":\"World Geodetic System 1984 (G2139)\",\"id\":{\"authority\":\"EPSG\",\"code\":1309}},{\"name\":\"World Geodetic System 1984 (G2296)\",\"id\":{\"authority\":\"EPSG\",\"code\":1383}}],\"ellipsoid\":{\"name\":\"WGS 84\",\"semi_major_axis\":6378137,\"inverse_flattening\":298.257223563},\"accuracy\":\"2.0\",\"id\":{\"authority\":\"EPSG\",\"code\":6326}},\"coordinate_system\":{\"subtype\":\"ellipsoidal\",\"axis\":[{\"name\":\"Geodetic longitude\",\"abbreviation\":\"Lon\",\"direction\":\"east\",\"unit\":\"degree\"},{\"name\":\"Geodetic latitude\",\"abbreviation\":\"Lat\",\"direction\":\"north\",\"unit\":\"degree\"}]},\"scope\":\"Not known.\",\"area\":\"World.\",\"bbox\":{\"south_latitude\":-90,\"west_longitude\":-180,\"north_latitude\":90,\"east_longitude\":180},\"id\":{\"authority\":\"OGC\",\"code\":\"CRS84\"}}}") }) not supported by Polars. You probably need to activate that data-type feature.
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Solution :

Remplacer :

- polars[rtcompat]          1.33.1

Par :

- polars[rtcompat,pyarrow]  1.33.1

```
uv pip uninstall polars[rtcompat]
uv pip install polars[rtcompat,pyarrow]
```

## just webapp (astro): illegal instruction (core dumped)

Problème :

```
$ npm run dev
Illegal instruction        (core dumped) npm run dev --verbose -- --verbose
```

Ce problème est identifié par les développeurs d'Astro :

[Regression: @astrojs/compiler-binding 0.5.3 SIGILL on Ivy Bridge (0.5.2 works) · Issue #220 · withastro/compiler-rs](https://github.com/withastro/compiler-rs/issues/220)

Solution :

Forcer l'utilisation du package plus ancien @astrojs/compiler-rs@0.5.2 qui n'a pas ce problème en ajoutant une section `overrides` dans le fichier `package.json` :

```
{
  "name": "webapp-astro",
  "type": "module",
  "private": true,
  "version": "0.0.1",
  "engines": {
    "node": ">=22.23.4"
  },
  "scripts": {
    [...]
  },
  "dependencies": {
    [...]
  },
  "overrides": {
    "astro": {
      "@astrojs/compiler-rs": "0.5.2"
    }
  }
}
```

Puis supprimer `package-lock.json` et réinstaller les dépendances :

```
rm package-lock.json
npm install
```
