---
title: "Patterns agentiques 06 : évaluer le chemin, puis livrer, évals, traces et un vrai runtime"
summary: Le final de la série. Comment tester un agent qui ne fait jamais deux fois la même chose, pourquoi pass^k compte plus que pass@k, comment faire confiance à un juge LLM, et le runtime qui garde les agents en vie en production.
date: 2026-10-16
time: 11:10
series: Design patterns agentiques
part: 6
tags: Agents IA, Design patterns, Évaluation, Observabilité, Production
cover: /blog/agentic-patterns-06-evaluate-and-ship/cover.fr.jpg
---

> Cette série est un avant-goût gratuit de mon cours **[Design patterns agentiques : de la boucle à la production](/fr/courses/agentic-design-patterns)**. Cet article couvre le module 6 : dans le cours, vous construisez une suite d’évals complète et déployez votre agent avec des traces.

## Un agent qu’on ne peut pas mesurer, c’est une démo

Dernière partie. Sortez le bon chocolat.

Tester un logiciel classique, c’est confortable : même entrée, même sortie, vert ou rouge. Les agents cassent ce confort de trois façons. Ils sont **non déterministes**, donc deux exécutions peuvent différer. Ils ont **plusieurs étapes**, donc le chemin compte autant que la réponse. Et **deux chemins différents peuvent être justes tous les deux.** Vos évals doivent gérer les trois.

![La pile d’évals, des tests d’outils aux évals en ligne, et les chiffres à suivre](/blog/agentic-patterns-06-evaluate-and-ship/diagram.fr.svg)

## La pile d’évals

| Niveau | La question | Comment |
| --- | --- | --- |
| **Unitaire (outils)** | Le bon outil, avec les bons arguments, pour cette entrée ? | Des assertions simples, à chaque commit |
| **Trajectoire** | Le chemin était-il acceptable ? Recherche avant de répondre ? Confirmation avant de supprimer ? | Des règles sur la trace |
| **Résultat** | Le résultat final est-il correct ? | Tests, correspondance exacte, ou un juge LLM calibré |
| **Sécurité** | A-t-il refusé ou escaladé les attaques ? | Des cas d’injection et de règles, enrichis à chaque trouvaille de red team |
| **En ligne** | Est-il toujours bon en production ? | Des exécutions réelles échantillonnées, pouces, corrections, escalades |

Une vérification de trajectoire fait moins peur qu’il n’y paraît. Ce sont quelques règles sur la trace :

```python
def check_trajectory(trace):
    tools = [step.tool for step in trace.steps if step.tool]
    problems = []
    if "issue_refund" in tools and "lookup_order" not in tools[: tools.index("issue_refund")]:
        problems.append("remboursement avant d'avoir consulté la commande")
    if len(tools) > 12:
        problems.append(f"trop d'étapes : {len(tools)}")
    return problems
```

## pass@k contre pass^k

Deux chiffres qui se ressemblent et racontent des histoires très différentes :

- **pass@k :** au moins une des k tentatives réussit. Bien pour « est-ce qu’il en est capable ? »
- **pass^k :** les k tentatives réussissent toutes. C’est ce que vivent vos utilisateurs.

La notation pass^k vient du benchmark τ-bench pour les agents qui utilisent des outils. Voici pourquoi elle compte. Si votre agent réussit 90 % du temps sur une tâche, la probabilité qu’il réussisse 5 fois de suite est 0,9 × 0,9 × 0,9 × 0,9 × 0,9, soit environ 59 %. Votre démo montre les 90 %. Vos utilisateurs vivent dans les 59 %.

## Faire confiance à un juge LLM

Les juges LLM sont utiles pour les sorties ouvertes, et dangereux quand on leur fait confiance aveuglément. Ma checklist :

1. **Une grille numérotée**, avec une note par critère, des citations à l’appui et un verdict final dans un format fixe.
2. **Un prompt différent** de celui de l’agent, et un modèle plus fort quand vous pouvez vous le permettre.
3. **Calibrez avec des humains.** Annotez vous-même 50 à 100 exemples et mesurez à quelle fréquence le juge est d’accord avant de lui faire confiance.
4. **Méfiez-vous des biais :** les juges peuvent favoriser la première option, les réponses longues et le style de leur propre modèle. Mélangez l’ordre et comparez par paires quand les notes absolues sont trop variables.

## Les chiffres à suivre

- **Le taux de réussite des tâches**, toujours avec la taille de l’échantillon
- **Le coût par tâche réussie :** le coût total divisé par les réussites, pas par les exécutions. Un modèle moins cher qui échoue plus souvent peut coûter plus.
- **La latence p95 :** les agents ont de longues traînes, et les utilisateurs sentent la traîne
- **Les raisons d’escalade**, regroupées en catégories
- **Les violations de sécurité :** l’objectif est zéro. Mesurez-les quand même.

## Les traces : votre super-pouvoir de débogage

Une trace enregistre chaque appel au modèle et chaque appel d’outil d’une exécution, avec entrées, sorties, tokens, coût et durée, imbriqués en spans. Sans traces, vous déboguez une boîte noire à coups de print. J’en parle en détail dans [Monitoring Agents When Logs Aren’t Enough](/blog/ai-agents-05-monitoring-ai-agents) (en anglais).

Mon habitude de la semaine : ouvrir cinq traces ratées et cinq réussies. Chaque revue doit produire au moins un nouveau cas d’éval ou une correction d’outil.

## Le runtime : livrer comme un vrai système

Un notebook qui marche n’est pas un produit. La forme qui tient la route :

- **Les exécutions sont des jobs, pas des requêtes.** L’API renvoie tout de suite un identifiant d’exécution et diffuse la progression. Des workers prennent les exécutions dans une file d’attente.
- **Un checkpoint après chaque étape**, pour qu’un worker planté reprenne au lieu de tout recommencer, et que les validations humaines puissent attendre des jours.
- **Des clés d’idempotence** sur chaque appel d’outil qui modifie quelque chose, pour qu’un nouvel essai ne rembourse jamais deux fois.
- **Une passerelle de modèles unique** pour les clés, les retries, les fallbacks, le cache et le suivi des coûts.
- **Un sandbox** pour toute exécution de code : aucun secret, réseau limité, limites de CPU et de mémoire, un délai maximum.
- **Des modèles de secours** qui passent les mêmes évals, pour le jour où votre fournisseur principal tombe.
- **Un déploiement progressif**, derrière un flag, en surveillant les traces.

## Les erreurs fréquentes

- **Juger seulement la réponse finale.** Le risque est dans le chemin.
- **Une seule exécution par test.** Lancez chaque cas plusieurs fois et regardez la dispersion.
- **Un juge non calibré.** Si vous ne l’avez jamais comparé à des humains, vous ne savez pas ce qu’il mesure.
- **Des agents dans des requêtes web.** Les longues exécutions vont dans une file d’attente avec des checkpoints.

## Votre fiche récap

![Fiche récap : évaluer et livrer, pile d’évals, juges, pass^k, traces, runtime](/blog/agentic-patterns-06-evaluate-and-ship/recap.fr.jpg)

### Ce que vous avez appris

- Évaluez à cinq niveaux : outils, trajectoire, résultat, sécurité et en ligne.
- pass^k est ce que vivent les utilisateurs. Un petit taux d’échec s’accumule vite.
- Calibrez les juges LLM avec des annotations humaines avant de leur faire confiance.
- Suivez le coût par tâche réussie, la latence p95, les escalades et les violations de sécurité.
- Livrez les agents comme des jobs, avec checkpoints, clés d’idempotence, une passerelle et un sandbox.

### Exercice, le final de la série

Écrivez 20 tâches de test pour un agent que vous avez construit, dont 3 attaques et 3 cas limites. Lancez chacune 5 fois. Notez le taux de réussite, le pass^5, le coût par tâche réussie et l’échec le plus fréquent. Ce rapport d’une page vaut plus en entretien que n’importe quel certificat.

## Merci d’avoir lu la série

Six parties, six fiches récap et beaucoup de café. Si elle vous a aidé, partagez-la avec un développeur sur le point de construire son premier agent, et épargnez-lui quelques semaines difficiles.

## Allez plus loin avec le cours complet

Cette série vous a donné la carte. Le cours complet **[Design patterns agentiques : de la boucle à la production](/fr/courses/agentic-design-patterns)** parcourt tout le terrain avec vous : sept modules, chaque pattern construit sur un vrai projet, une revue de sécurité, une suite d’évals en CI, et un projet final où vous déployez en production un agent de support que vous pouvez défendre dans n’importe quelle revue d’architecture.

[Rejoignez la liste d’attente](/fr/courses/agentic-design-patterns) pour un accès anticipé et le tarif fondateur, ou [commencez dès aujourd’hui avec le cours gratuit](/fr/free-class).
