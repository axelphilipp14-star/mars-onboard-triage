# Pour Axel — phase D (campagne de mesure)

Mis à jour : 22/11/2026, 18 h 55. La campagne tourne seule sur Kaggle (notebook85c9e5515c). Tu n'as rien à surveiller.
Ces tâches te font comprendre et défendre le projet. Fais-les dans l'ordre que tu veux. Dépose ce que tu rends dans `docs/retours-axel/` (ou dans le coffre, dossier `projet gpu kaggle/`, je le recopie).

---

## 1. [ ] Comprendre — la fuite qui gonflait le score (20 min)

**Pourquoi ça compte :** c'est la découverte la plus forte du projet. Dans la vidéo et face aux auteurs, c'est toi qui devras l'expliquer.

**L'explication d'abord.**
- *Image CTX* : une grande photo de Mars prise par la caméra CTX de l'orbiteur MRO.
- *Patch* : un petit carré de 200 × 200 pixels découpé dans une image CTX. DoMars16k contient 16 150 patchs tirés de 163 images CTX.
- *Jeu d'entraînement / jeu de test* : les images qui servent à apprendre, et celles qu'on garde de côté pour noter le modèle à la fin.
- *Fuite* : quand le test contient des choses que le modèle a déjà vues pendant l'entraînement.

Analogie : un prof découpe 10 photos de classe en morceaux. Il te fait réviser sur la plupart des morceaux, puis il t'interroge sur les autres morceaux… des mêmes photos. Tu reconnais les visages, pas parce que tu sais reconnaître des gens, mais parce que tu as déjà vu ces photos.

Exemple chiffré :
- Les auteurs ont tiré les patchs au hasard, un par un.
- Résultat : les 1 614 patchs de test viennent tous d'images CTX déjà vues à l'entraînement. 195 chevauchent même un patch d'entraînement.
- Score avec ce découpage : 93,8 %.
- On a refait le découpage : une image CTX entière va soit en entraînement, soit en test, jamais les deux.
- Nouveau score, même modèle : 84,3 %.
- La fuite gonflait le score de 9,5 points.

Règle : on découpe les données par la plus grande unité indépendante (ici l'image CTX), pas par le plus petit morceau.

**Ta tâche :** explique-le à voix haute en moins de 2 minutes, comme si c'était la vidéo. Puis réponds par écrit :
1. Pourquoi un patch de test qui vient d'une image CTX déjà vue rend le test trop facile ?
2. Le nouveau découpage fait perdre 9,5 points. Est-ce que le modèle est devenu moins bon ?
3. Dans quel autre domaine (pas Mars) la même fuite pourrait arriver ?

**Tu rends :** `docs/retours-axel/01-fuite.md` (tes 3 réponses + ce que tu n'as pas compris).

---

## 2. [ ] Comprendre — pourquoi un seul bit casse le FP32 et pas l'INT8 (30 min)

**Pourquoi ça compte :** c'est le cœur de la partie radiations. Le chiffre clé du rapport en dépend.

**L'explication d'abord.**
- *Bit* : un 0 ou un 1 dans la mémoire.
- *Bit-flip* : une particule venue de l'espace frappe la mémoire et change un 0 en 1 (ou l'inverse).
- *Poids* : un des 1,5 million de nombres que le modèle a appris.
- *FP32* : chaque poids écrit sur 32 bits, dont 8 bits d'« exposant » qui disent la taille du nombre (comme « × 10 puissance quelque chose »).
- *INT8* : chaque poids arrondi à un entier entre −127 et 127, écrit sur 8 bits, puis multiplié par une petite échelle fixe.
- *Bornage* : après un flip, on ramène le poids dans la plage qu'il avait avant (son minimum et son maximum d'origine).

Exemple chiffré :
- Un poids vaut 0,02 en FP32.
- Un flip tombe sur le bon bit de l'exposant : le poids devient environ 0,02 × 2^128, un nombre gigantesque.
- Ce nombre se propage dans tout le calcul, et la sortie devient « pas un nombre » (NaN). Le modèle est mort.
- En INT8, le même poids vaut par exemple 12. Le pire flip le change en 12 − 128 = −116. C'est faux, mais borné : au pire 127 fois l'échelle.
- Mesure : à 1 bit sur 1 million, le FP32 brut tombe à 41 %, l'INT8 garde 82,5 %, le FP32 bornée 82,7 %.

Règle : ce qui tue un réseau, ce n'est pas le nombre de flips, c'est la taille maximale qu'un seul flip peut donner à un poids.

**Ta tâche :** dessine sur ton carnet un poids FP32 (signe, exposant, mantisse) et un poids INT8, et marque où un flip fait le plus de dégâts. Puis réponds :
1. Pourquoi le bornage sauve-t-il le FP32 ?
2. L'INT8 prend 4 fois moins de mémoire. Est-ce que ça veut dire 4 fois moins de flips ? Pourquoi ça aide aussi ?
3. Entraîner avec des flips n'a rien apporté (73,3 % contre 73,1 % pour le témoin). Qu'est-ce qui expliquait le gain vu au début ?

**Tu rends :** `docs/retours-axel/02-bitflips.md` + photo du dessin.

---

## 3. [ ] Lire la source — le papier DoMars16k (1 h)

**Pourquoi ça compte :** tout le projet repose sur ce jeu de données. Tu vas écrire aux auteurs : il faut l'avoir lu. Bonus utile : la table 2 donne les codes des classes (fsg, fse, fss…), que je n'ai vérifiés que par une source secondaire.

**Le papier :** Wilhelm et al., « DoMars16k: A Diverse Dataset for Weakly Supervised Geomorphologic Analysis on Mars », Remote Sensing 2020, doi 10.3390/rs12233981 (accès libre sur mdpi.com).

**Ta tâche :** lis les sections 1, 3 et 4 en entier (saute les formules si besoin). Écris une fiche [lu] :
- ce qu'ils ont fait, en 3 phrases ;
- comment ils ont découpé entraînement / test (cherche la phrase exacte) ;
- les codes des 3 classes « pentes » dans la table 2 : fsg = ?, fse = ?, fss = ? ;
- une question que tu poserais aux auteurs.

**Tu rends :** `docs/retours-axel/03-lu-domars16k.md`.

---

## 4. [ ] Relier aux gens — 3 personnes à qui le projet apporte quelque chose (30 min)

**Pourquoi ça compte :** le projet sert aussi à rencontrer des gens qui travaillent sur l'IA dans le spatial. Un message utile doit leur apporter quelque chose avant de demander (voir la note Prospection du coffre).

**Ta tâche :** trouve 3 personnes (nom, poste, lien public). Pistes : les auteurs de DoMars16k (TU Dortmund), les auteurs de Mars-Bench (NeurIPS 2025, qui gardent le découpage avec fuite), une équipe européenne qui fait de l'IA à bord (ESA Φ-lab, une start-up). Pour chacune, une ligne : « ce que le projet leur apporte » (par exemple : la vérification de fuite, le script de découpage propre, les chiffres de tenue aux radiations).

**Tu rends :** `docs/retours-axel/04-contacts.md`. Je n'écris ni n'envoie rien sans ton accord.

---

## 5. [ ] Décider — ce qu'on garde dans le rapport et la vidéo (15 min)

**Pourquoi ça compte :** le rapport fait 4 à 6 pages et la vidéo 10 à 15 minutes. Tout ne rentre pas.

**Ta tâche :** choisis et écris en une ligne pour chaque point :
1. L'entraînement avec flips (sans effet mesurable) : on le garde comme « testé, sans effet » ou on le coupe ?
2. La tempête solaire (R5 tient seulement si on nettoie la mémoire toutes les heures ; 12 h ne suffit pas) : on le présente comme un échec, une condition, ou une piste ?
3. L'ordre de la vidéo : la fuite d'abord, ou le tri d'images d'abord ?

**Tu rends :** une ligne par point dans `docs/A_TRANCHER.md` (section « Réponses d'Axel »).
