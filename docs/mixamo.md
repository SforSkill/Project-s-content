# Mixamo : pipeline local uniquement

Les clips et personnages Mixamo (Adobe) ne sont **jamais** versionnés dans ce dépôt (licence non redistribuable en
tant que bibliothèque autonome). Le jeu fonctionne avec les clips CC0 Quaternius (`docs/animations.md`).

## Clips utiles à récupérer localement (squelette « Without Skin », FBX 30 fps)
Rifle Idle, Rifle Walking (avant/arrière/gauche/droite), Rifle Run (non utilisé : pas de sprint), Crouch Idle, Crouch
Walking, Standing Turn Left/Right 90, Jump / Falling Idle / Landing, Firing Rifle, Reloading, Rifle Aiming Idle, Pistol
Idle/Walk/Fire, Stab/Knife Slash, Hit Reaction, Death, Throw Grenade, Plant/Defuse (Kneeling Idle + Pick Up).

## Pipeline local
1. Se connecter à mixamo.com avec son propre compte, télécharger chaque clip en FBX « Without Skin », « In Place »
   coché pour les déplacements, dans `~/assets-cache/mixamo/` (hors dépôt, ajouté localement à `.git/info/exclude`).
2. Importer dans Blender 4.2 headless, retargeter les os `mixamorig:*` vers les noms `quaternius-ual65`
   (Hips->pelvis, Spine/Spine1/Spine2->spine_01..03, Head->Head, LeftArm->upperarm_l, etc.), échelle 39.37 sur os et
   translations comme dans `tools/asset-pipeline/import_character.py`, puis exporter en GLB local.
3. Placer le GLB dans `assets/animations/local/` : ce dossier est ignoré par git et absent du manifeste public ;
   le client le charge s'il existe et retombe sur les clips CC0 sinon.
