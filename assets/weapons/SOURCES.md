# Modèles d'armes texturés

Le client dessine une arme avec `assets/weapons/<id>.glb` quand ce fichier existe ; `<id>` est l'identifiant de `configs/weapons.toml`. Les autres armes gardent les modèles intégrés au client. Conventions : unités du jeu (1 u = 2,54 cm), canon vers −z, origine à la prise de la main droite. Une grenade est modélisée autour du centre de son corps : le client la place sur la prise de la grenade procédurale.

| Fichier | Arme | Création Creative Factory | Triangles | Poids |
|---|---|---|---|---|
| `rifle.glb` | AR-7 « Kestrel » | `fusil-assaut-texture` v7 (id `413bf2243435`, validée), `game.glb` | 2 396 | 2,4 Mo |
| `flash.glb` | Flash | `grenade-flash` v4 (id `a159cb8fd1aa`, à revoir), `game.glb` | 2 180 | 119 Ko |

## Provenance et licences

- **AR-7** : modèle procédural original (Blender, `fusil-assaut` v8). Matériaux acier bronzé (`acier-bronze-arme` v3) et bakélite (`bakelite-arme` v2) créés dans MaterialCraft : licence `LicenseRef-Projet-S`. Le bois est le scan **wood_table_worn** de [Poly Haven](https://polyhaven.com/a/wood_table_worn), sous licence **CC0 1.0**.
- **Flash** : script procédural original (`scripts/grenade_flash.py`, Blender 5.2), archétype M84, sans texture : licence `LicenseRef-Projet-S`.

Aucun modèle ni texture ne provient d'un autre jeu.

## Régénérer

Le `game.glb` de l'AR-7 (17,6 Mo, textures de 1024 px) est réduit à 512 px sans toucher à la géométrie, car le client ne décode pas le JPEG :

```
python tools/asset-pipeline/shrink_glb.py <workspace>/fusil-assaut-texture/v007/game.glb assets/weapons/rifle.glb --max 512
```

La flash est copiée telle quelle. Empreintes SHA-256 des sources :

- AR-7 : `4b32037b4515068186e793de6cdf22fa3ac544ba0e99a4b50457c331d350e641` ;
- flash : `fe54832d6df08ccd42da472549c0e27a34751c1eb47c1a5b1fceae19453a0528`.
