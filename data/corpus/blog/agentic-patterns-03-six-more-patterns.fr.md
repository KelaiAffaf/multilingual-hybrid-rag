---
title: "Patterns agentiques 03 : chaînes, votes, critiques et code, six autres patterns à connaître"
summary: Chaînage de prompts, vote en parallèle, évaluateur-optimiseur, ReWOO, Reflexion et code comme action. Ce que chacun apporte, ce qu’il coûte, et un sélecteur pour choisir le moins cher qui fonctionne.
date: 2026-10-16
time: 11:40
series: Design patterns agentiques
part: 3
tags: Agents IA, Design patterns, Raisonnement, Workflows
cover: /blog/agentic-patterns-03-six-more-patterns/cover.fr.jpg
---

> Cette série est un avant-goût gratuit de mon cours **[Design patterns agentiques : de la boucle à la production](/fr/courses/agentic-design-patterns)**. Cet article couvre le module 3 : dans le cours, vous implémentez chaque pattern et les comparez sur les mêmes tâches.

## L’étagère à épices

Les cinq patterns essentiels de la [partie 2](/fr/blog/agentic-patterns-02-five-core-patterns) sont vos recettes de base. Ces six-là sont l’étagère à épices : de petits ajouts qui corrigent un problème précis. Bien choisis, le plat chante. Tous en même temps, et plus personne ne sent rien.

## Partir du problème

![Un sélecteur qui relie chaque problème au pattern le moins coûteux qui le résout](/blog/agentic-patterns-03-six-more-patterns/diagram.fr.svg)

Le sélecteur ci-dessus se lit de haut en bas : nommez votre problème, puis prenez le pattern le moins cher qui le résout. Passons à l’étagère.

## 1. Chaînage de prompts avec contrôles

Une suite fixe d’appels où chaque sortie alimente la suivante, avec un **contrôle** dans le code entre les étapes.

```python
outline = llm(OUTLINE, topic)
assert 4 <= len(outline.sections) <= 6, "contrôle : forme du plan"
drafts = [llm(DRAFT, section) for section in outline.sections]
assert all(cites_a_source(d) for d in drafts), "contrôle : chaque section cite une source"
return llm(POLISH, "\n".join(drafts))
```

**Ce que ça apporte :** chaque appel a une tâche simple, donc la qualité monte. **Ce que ça coûte :** de la latence, car les étapes s’enchaînent. **À utiliser quand** vous pouvez écrire les étapes. C’est aussi le [workflow pré-planifié](/blog/ai-agents-03-aot-vs-jit-workflows) de ma série AI Agents (en anglais).

## 2. Parallélisation : découpage et vote

Deux variantes du « faire plusieurs choses à la fois » :

- **Découpage :** séparer une tâche en parties indépendantes et les lancer ensemble. Cinq contrôles de conformité, cinq appels en parallèle, chacun centré sur une règle.
- **Vote :** lancer la même tâche plusieurs fois et combiner. Un vote à la majorité pour une classification, ou un juge qui choisit le meilleur de trois brouillons.

```python
votes = await asyncio.gather(*[classify(ticket) for _ in range(3)])
label = Counter(votes).most_common(1)[0][0]
```

**Ce que ça apporte :** moins de variabilité sur les décisions importantes. **Ce que ça coûte :** n fois les tokens. Réservez-le aux décisions où une erreur fait mal.

## 3. Évaluateur-optimiseur

C’est la réflexion avec un évaluateur dédié, et le nom que vous entendrez en revue d’architecture. Un modèle génère, un autre note selon une grille claire, et on recommence jusqu’à ce que ça passe. Il brille quand chaque itération améliore vraiment le résultat : traductions, requêtes de recherche, documents structurés avec des règles strictes.

La règle que je ne casse jamais : **la grille est écrite, numérotée et courte.** Un évaluateur avec une grille floue invente ses propres goûts.

## 4. ReWOO : planifier tous les appels d’outils à l’avance

ReWOO (*Reasoning WithOut Observation*, Xu et al., 2023) pousse la planification à l’extrême. Le planificateur écrit tout le plan, y compris chaque appel d’outil, avec des emplacements pour les résultats. Un worker exécute les outils sans redemander au modèle. Un solveur combine les preuves à la fin.

```text
Plan :     #E1 = search("chiffre d'affaires 2025 de l'entreprise X")
           #E2 = search("chiffre d'affaires 2025 de l'entreprise Y")
           #E3 = calculator("#E1 - #E2")
Réponse :  répondre avec #E1, #E2, #E3
```

**Ce que ça apporte :** beaucoup moins de tokens, car le modèle ne relit pas un historique qui grossit à chaque étape. **Ce que ça coûte :** si un outil renvoie quelque chose de surprenant, rien ne s’adapte. **À utiliser quand** la séquence d’outils est prévisible et que vous l’exécutez à grande échelle.

## 5. Reflexion : apprendre de ses ratés

Reflexion (Shinn et al., 2023) ajoute une mémoire à la réflexion. Après une tentative ratée, l’agent écrit une courte note sur ce qui n’a pas marché. La tentative suivante commence avec ces notes dans le contexte.

```python
lessons = []
for attempt in range(3):
    answer = solve(task, lessons=lessons)
    result = run_tests(answer)
    if result.ok:
        return answer
    lessons.append(llm(f"En une phrase, pourquoi cela a-t-il échoué ? {result.errors}"))
```

C’est comme les notes dans la marge d’un livre : la deuxième lecture est meilleure grâce à ce qu’on a griffonné pendant la première. Ça marche le mieux avec un signal clair de réussite, comme des tests qui passent.

## 6. Le code comme action

Au lieu d’un appel d’outil JSON par étape, l’agent **écrit un programme** qui appelle des outils, boucle et calcule, puis l’exécute dans un sandbox. La version de recherche s’appelle *CodeAct* (Wang et al., 2024), et c’est l’idée derrière la plupart des agents de code et d’analyse de données. Un seul script peut remplacer dix tours de boucle.

**L’indispensable :** un vrai sandbox. Aucun secret à l’intérieur, réseau limité, limites de CPU et de mémoire, un délai maximum, et les erreurs renvoyées au modèle pour qu’il corrige son propre code.

## Et la recherche arborescente ?

Tree of Thoughts et la recherche arborescente d’agents explorent plusieurs étapes candidates et reviennent en arrière depuis les impasses. Ça peut être brillant quand une seule mauvaise étape coûte très cher et que les options sont peu nombreuses. Ça multiplie aussi vos appels au modèle. Je les enseigne dans le cours, mais en production, j’y recours en dernier.

## Les erreurs fréquentes

- **Voter sur tout.** Trois fois le coût pour des décisions que personne ne remarquerait.
- **ReWOO sur une cible mouvante.** Si les outils vous surprennent souvent, il vous faut ReAct.
- **Reflexion sans vrai signal.** Des notes sur des suppositions ne sont que d’autres suppositions.
- **Exécuter du code sur votre ordinateur « pour l’instant ».** Sandbox dès le premier jour.

## Votre fiche récap

![Fiche récap : six autres patterns, chaînage, vote, évaluateur, ReWOO, Reflexion, CodeAct](/blog/agentic-patterns-03-six-more-patterns/recap.fr.jpg)

### Ce que vous avez appris

- Les chaînes avec contrôles transforment un appel difficile en plusieurs appels simples.
- Le vote achète de la fiabilité avec du calcul, pour les décisions qui comptent.
- Un évaluateur a besoin d’une grille courte et numérotée.
- ReWOO économise des tokens sur des séquences prévisibles, Reflexion apprend d’une tentative à l’autre.
- Le code comme action est puissant, et exige un vrai sandbox.

### Exercice

Prenez une classification que votre application fait déjà. Lancez-la 3 fois par entrée sur 30 exemples et comparez la précision d’un appel unique à celle du vote à la majorité. L’amélioration vaut-elle 3 fois le coût ? Écrivez votre réponse, chiffres à l’appui.

## Allez plus loin avec le cours complet

Dans le **module 3** de [Design patterns agentiques](/fr/courses/agentic-design-patterns), vous implémentez ces six patterns, les lancez sur les mêmes tâches et remplissez votre propre sélecteur avec de vrais chiffres de coût et de qualité.

**Prochain épisode :** garder la boucle dans les clous, avec des garde-fous, une validation humaine et des budgets. Rendez-vous dans la partie 4.
