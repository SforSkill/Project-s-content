# Kovna : évaluation (2026-12-03)

Les notes sont sur 10 ; l'objectif de la mission était 10 partout. Elles s'appuient sur les captures (`captures.jpg`, regardées une par une), les mesures (`analyse-layouts.md`, `README.md`) et les tests du dépôt. **Aucun playtest humain n'a eu lieu** : les critères qui en dépendent sont notés sur la géométrie seule, et le préciser fait partie de la note.

| Critère | Note | Preuves | Défauts |
|---|---|---|---|
| Direction artistique | 4 | La palette est tenue : béton clair, brique, acier bleuté, rouille, bois, repères jaune (A) et bleu (B), lumière de fin d'après-midi. Silos, cheminées et bouleaux sur les toits racontent le lieu. | Murs en grands aplats et dessus des murs plats. Peu de nature au sol : 12 touffes d'herbe, pas de mousse, de lierre ni de décalques. Les marqueurs de zone roses du moteur teintent les sites. On est loin d'un rendu semi-réaliste AAA. |
| Qualité des matériaux | 3 | PBR par prop : couleur de base et normale générées. Les murs utilisent les matériaux existants du moteur (`concrete`, `brick`, `plaster`…). | Textures de 256 px. Rugosité et métal sont des constantes. Pas d'usure, de salissure ni de variation sur les murs. |
| Qualité des modèles | 4 | 12 props lisibles, de 56 à 826 triangles, avec pivot et échelle justes. Ils sont vérifiés en planche et en jeu. | Formes simples, sans biseaux, sans LOD, sans détail de silhouette. Les bouleaux sont stylisés low-poly, en décalage avec le reste. |
| Cohérence architecturale | 4 | La hiérarchie des espaces se comprend : cour, halle, crassier, couloirs de service. Les fermes et le four font lire la halle B. | Les volumes restent ceux du blockout : boîtes de 224 u, sans toiture ni fenêtres, portes ou corniches. Les cheminées de 1300 u sont posées sur des murs. |
| Lisibilité compétitive | 6 | Routes nettes, plaques A et B visibles de loin, couverts contrastés sur le sol, 16 callouts dans la carte. Aucune ligne de vue au-delà de 2000 u. | La lisibilité réelle se mesure en playtest (protocole écrit, non joué). Certains couloirs se ressemblent : Loop, Canal, Long (vues 16 à 19). |
| Profondeur stratégique | — (5 sur la géométrie) | Trois voies, un mid avec un accès asymétrique, une rotation A → B de 7,5 s, des zones disputées identifiées (Gate, Hatch). | Non évaluable sans joueurs. Utilitaires (fumées, flashs) non étudiés. |
| Qualité du layout | 6 | Temps de trajet dans les fenêtres visées, testés par `maps_nav` (`kovna_*`). Spawns reliés aux deux sites. Des bots jouent une partie complète. | Équilibre non validé. Hypothèses à vérifier : Gate disputée, Hatch favorable à la défense (voir `playtest.md`). |
| Optimisation | 8 | 281 FPS de moyenne, p99 4,5 ms, 10 joueurs, au niveau de Foundry (287 FPS). Kit de 2,9 Mo, ambiance de 1,4 Mo. | Une seule machine et une seule mesure. Pas de LOD ni d'occlusion propres à la carte, pas de mesure sur une machine modeste. |
| Intégration au moteur | 7 | Carte générée par `ps-mapgen`, manifeste à jour, tests du contenu et du client au vert, clippy propre. Le serveur embarqué fait tourner une partie compétitive avec 9 bots et enregistre le replay. | Le masquage des briques et l'ambiance demandent la modification du client, qui n'est pas encore fusionnée. Avec un client plus ancien, les briques recouvrent les modèles et l'ambiance est ignorée sans erreur. |
| Qualité des collisions | 7 | Les collisions des couverts sont identiques au blockout mesuré. Le hull passe partout, aucun spawn n'est dans une brique, la balistique suit les matériaux. | Collisions en boîtes englobantes : le silo est rond, les fûts sont regroupés en une boîte. Décors sans collision (tuyaux, fermes), hors d'atteinte. |
| Qualité de la minimap | 6 | `minimap.png`, générée depuis la carte : hauteurs, sites, zones d'achat, spawns, callouts. Rien n'est dessiné à la main, elle reste donc juste après chaque modification. | Le client n'a pas de minimap en jeu. Le rendu est schématique, sans indication des passages traversables par les balles. |
| Identité originale | 5 | Layout, props, textures et son créés ici. Aucun asset d'un autre jeu. Le thème de l'aciérie que la nature reprend se lit sur les silos, le four, les cheminées et les bouleaux. | La nature reprend peu de place, et la silhouette générale reste générique. |

## Améliorations faites pendant la mission

- Le client masquait les modèles sous les briques : le client ne dessine plus la brique d'un prop chargé, ce qui est vérifié en capture.
- Le vent était trop aigu (centroïde à 6,7 kHz) : un filtre d'ordre 3 l'a ramené à 866 Hz, et la boucle a été remixée.
- Des décors étaient mal placés : tuyaux devant des ouvertures, plaque B derrière une caisse. Ils ont été déplacés.
- Le kit pesait 11,9 Mo : les textures ont été réduites, il pèse 2,9 Mo.
- Six cadrages de captures étaient ratés (mur, caméra dans une caisse) : ils ont été refaits.

## Ce qui reste (par priorité)

1. Playtests humains selon `playtest.md`. Sans eux, ni l'équilibre ni la profondeur stratégique ne peuvent être notés.
2. Écouter l'ambiance : elle n'a été vérifiée qu'au spectrogramme.
3. Habiller l'architecture :
   - corniches et acrotères sur les murs ;
   - toiture partielle de la halle B ;
   - portes et fenêtres murées en props ;
   - décalques de mousse et de salissure.
   Ce travail demande des props de façade et, pour les décalques, une fonction du moteur qui n'existe pas.
4. Matériaux de murs propres à Kovna (béton taché, brique patinée), avec rugosité texturée.
5. Mesures sur une machine modeste, et LOD pour la cheminée et le silo si besoin.
6. Minimap en jeu, à faire dans le client.
