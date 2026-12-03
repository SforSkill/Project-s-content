# Kovna : protocole de playtest 5v5

Les mesures de `analyse-layouts.md` (temps de trajet, lignes de vue, matchs de bots) décrivent la géométrie, pas l'équilibre. Ce protocole sert à recueillir les premières données humaines. **Aucune donnée de playtest n'existe à ce jour.**

## Objectifs

1. Vérifier que chaque site se prend et se défend : ni site imprenable ni site gratuit.
2. Repérer les positions réellement tenues et les angles que les mesures n'avaient pas vus : deck, crassier, caisses, boosts.
3. Mesurer les temps réels : premier contact, pose, retake, rotation.
4. Recueillir la lisibilité : orientation, callouts, repères visuels et sonores.

## Préparation

- Build : client et contenu de la même révision (empreinte du manifeste identique, `Project-S --check`). Noter les deux révisions dans la feuille.
- Serveur dédié 128 Hz, mode `competitive` (MR15), carte `de_kovna`, replays activés : le serveur enregistre un `.psrp` par match.
- 10 joueurs, équipes équilibrées autant que possible. Noter le niveau déclaré de chacun.
- Briefing de 5 minutes : minimap (`minimap.png`) et callouts. Pas de consignes de stratégie.
- Une partie d'échauffement en deathmatch ou en exploration libre, 10 minutes, non comptée.

## Déroulement

| Session | Contenu | Durée |
|---|---|---|
| 1 | Match complet MR15 (changement de côté à la manche 16) | ~45 min |
| 2 | Retakes : 5 manches par site, 3 attaquants posés contre 4 défenseurs, puis inversion | ~20 min |
| 3 | Match complet MR15, équipes mélangées | ~45 min |
| 4 | Questionnaire et discussion | 15 min |

Prévoir au moins **trois soirées** avec des groupes différents avant de conclure : un seul match ne permet aucune conclusion statistique.

## Données à relever

Par manche, depuis le replay ou une fiche tenue par un observateur :

- vainqueur, côté, type de fin (élimination, explosion, désamorçage, temps) ;
- site attaqué (A ou B) ou rotation, et site de pose ;
- temps du premier contact, de la pose, de la fin ;
- économie des deux équipes (éco, force-buy, full buy), pour séparer les manches comparables ;
- lieu du premier kill : callout le plus proche.

Agrégats à calculer seulement sur les manches en full buy des deux côtés :

- taux de victoire attaque/défense, par site ;
- taux de retake réussi ;
- répartition des premiers kills par zone, en carte de chaleur sur la minimap.

Avec moins d'une centaine de manches comparables, présenter les nombres bruts avec leur effectif (par exemple 7/12), jamais en pourcentage seul.

## Questionnaire (1 à 5, plus un commentaire libre)

1. Je savais où j'étais sur la carte.
2. Les callouts étaient clairs et faciles à dire.
3. Le site A me semblait jouable en attaque / en défense.
4. Le site B me semblait jouable en attaque / en défense.
5. Le mid (crassier) avait un intérêt.
6. J'ai été tué par un angle que je ne pouvais pas lire.
7. La carte était agréable à regarder ; l'ambiance sonore gênait ou aidait.
8. Performances : saccades, chutes de FPS (préciser la machine).

## Points à surveiller (hypothèses des mesures)

- **Gate** : atteinte presque en même temps par les deux camps (7,8 s contre 7,9 s). Un risque de rush défensif est possible.
- **Hatch** : 6,4 s pour la défense, 11 s pour l'attaque. L'attaque doit-elle la conquérir, ou est-elle tenue trop facilement ?
- **Deck de B** (96 u) : position dominante. Vérifier qu'il se dégage depuis Hatch et Canal.
- **Crassier** : sa face nord et sa face est sont des murs. La défense doit en faire le tour. Vérifier que ce n'est pas un piège sans issue.
- **Fûts** (`metal_thin`) : la pénétration des balles diffère de celle des caisses. Vérifier qu'elle se lit.
- **Silos et cheminées** : ils servent de repères. Vérifier qu'ils aident l'orientation.

## Décider

- Pour tout changement, noter la donnée qui le motive, l'effectif et le replay de référence.
- Un seul changement de layout à la fois entre deux sessions, via `kovna.rs`, sans modifier le `.ron` à la main. Refaire ensuite les tests `kovna_*` et la minimap.
- Ne publier aucun taux d'équilibrage sans effectif ni méthode.
