# likeapro

[![CI](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

**Un skill Claude qui regarde comment font les pros, garde la solution la plus simple, puis prouve que ça marche.**

[English version](README.md)

```
/likeapro je veux lancer un petit podcast, seul, avec 100 € de budget
```

## Comment ça marche

```mermaid
flowchart LR
    A[Comprendre] --> B[Regarder les pros] --> C[Choisir le plus simple] --> D[Exécuter] --> E[Prouver] --> F[Faire le rapport] --> G[Garder la fiche]
    G -. prochaine fois .-> A
    E -- ça ne marche pas --> D
    D -- 3 échecs --> C
```

| Étape | Résultat |
|---|---|
| **Comprendre** | Les questions nécessaires, posées en une fois, puis le vrai but et une preuve de réussite observable |
| **Regarder les pros** | Des modèles du même domaine et dans la même situation si possible, puis un tableau : étapes, outils précis, raisons, sources |
| **Choisir le plus simple** | Un seul choix, et ce qui a été enlevé |
| **Exécuter** | Une étape à la fois, avec ton accord avant toute action difficile à annuler |
| **Prouver** | Un essai en conditions réelles |
| **Faire le rapport** | Le plan suivi, les termes techniques expliqués et comment le refaire soi-même |
| **Garder la fiche** | Une `PROJECT-NOTES.md` dans le dossier, relue avant d'améliorer ou de réparer |

Il sert pour le code, mais aussi pour une vidéo, une pub, de la prospection ou un document.
Les instructions du skill sont en anglais ; le rapport est écrit dans ta langue.

## Installation

Télécharge le dépôt (**Code → Download ZIP**, ou `git clone`), puis ouvre un terminal dans son dossier.

### Claude Code

```bash
bash install.sh
```

Ouvre une nouvelle session et tape `/likeapro`. Une version déjà présente est sauvegardée, pas écrasée. Pour le retirer : `bash install.sh --uninstall`.

<details>
<summary>Ou comme plugin</summary>

```bash
claude plugin marketplace add ./
claude plugin install likeapro@likeapro
```

La commande devient alors `/likeapro:likeapro`. Choisis l'une des deux méthodes, pas les deux.

</details>

### claude.ai

```bash
python3 scripts/build.py
```

Ajoute ensuite `dist/likeapro.skill` dans tes skills.

## Structure

```
skills/likeapro/SKILL.md     le skill : les instructions que Claude suit
install.sh                   installation et retrait
scripts/build.py             vérifie le skill et crée le paquet
scripts/eval_triggers.py     teste le déclenchement avec de vraies sessions
evals/triggers.json          les demandes de ce test
tests/                       tests automatiques
.claude-plugin/              format plugin Claude Code
.github/workflows/           tests et paquet sur GitHub
```

## Développement

Python 3.9 ou plus, sans dépendance.

```bash
python3 scripts/build.py --check          # vérifie le skill
python3 -m unittest discover -s tests     # lance les tests
python3 scripts/eval_triggers.py          # teste le déclenchement (consomme ton quota Claude)
```

Pour changer le comportement, modifie `skills/likeapro/SKILL.md`. Garde le « quand l'utiliser » au début de la description : quand beaucoup de skills sont installés, Claude n'en voit que les premiers mots.

## Limites

- Il fait de vraies recherches web : c'est plus lent et cela consomme plus qu'une réponse directe.
- Il réduit les erreurs, il ne les supprime pas.

## Crédits

Inspiré en partie de [makenomistakes](https://github.com/npmiaman/makenomistakes) d'Aman Pandit (licence MIT) : effort dosé selon le risque, preuve en conditions réelles, arrêt après trois échecs.

## Licence

[MIT](LICENSE)
