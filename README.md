# Famileo Photo Downloader

Script Python pour telecharger toutes les photos uploadees sur un compte [Famileo](https://www.famileo.com).

Les photos sont organisees par pad (groupe familial) dans des sous-dossiers, avec le format de nom `{date} {prenom} {nom}.jpg`.

Le script est incremental : les photos deja presentes sur le disque ne sont pas re-telechargees, ce qui permet de le relancer regulierement pour recuperer les nouvelles photos.

## Installation

```bash
git clone https://github.com/pierreyvesorban/famileo-downloader.git
cd famileo-downloader
pip install -r requirements.txt
```

## Utilisation

```bash
python3 download_photos.py -u "votre@email.com" -p "votre_mot_de_passe"
```

### Options

| Option | Description |
|---|---|
| `-u`, `--username` | Email du compte Famileo (obligatoire) |
| `-p`, `--password` | Mot de passe Famileo (obligatoire) |
| `-o`, `--output` | Dossier de destination (defaut: `./photos`) |

### Exemple avec dossier personnalise

```bash
python3 download_photos.py -u "votre@email.com" -p "votre_mot_de_passe" -o ~/Images/famileo
```

## Structure des fichiers telecharges

```
photos/
  Nom du pad/
    2025-01-15 12-30 Marie Dupont.jpg
    2025-01-14 18-45 Jean Martin.jpg
    ...
```

## Prerequis

- Python 3.7+
- Un compte Famileo actif
