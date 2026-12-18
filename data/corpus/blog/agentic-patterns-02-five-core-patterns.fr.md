---
title: "Patterns agentiques 02 : les cinq patterns essentiels derrière la plupart des vrais agents"
summary: ReAct, plan-and-execute, réflexion, routage et superviseur-workers. Ce que fait chacun, un squelette de code court, où ça casse, et quand y recourir.
date: 2026-10-16
time: 11:50
series: Design patterns agentiques
part: 2
tags: Agents IA, Design patterns, ReAct, Planification, Multi-agent
cover: /blog/agentic-patterns-02-five-core-patterns/cover.fr.jpg
---

> Cette série est un avant-goût gratuit de mon cours **[Design patterns agentiques : de la boucle à la production](/fr/courses/agentic-design-patterns)**. Cet article couvre le module 2 : dans le cours, vous construisez les cinq patterns sur un même projet de support, sans framework.

## Cinq recettes, une seule cuisine

Je vois ces cinq patterns comme les recettes de base d’un bon livre de cuisine : une fois qu’on maîtrise une pâte, une crème et une sauce, chaque dessert sophistiqué n’est qu’une combinaison. La plupart des agents en production sont l’un de ces cinq patterns, ou deux mélangés.

![Les cinq patterns essentiels : ReAct, planification et exécution, réflexion, routage, superviseur et workers](/blog/agentic-patterns-02-five-core-patterns/diagram.fr.svg)

## 1. ReAct : raisonner, agir, observer

**L’idée.** Le modèle alterne entre réflexion et action. Il décide d’un appel d’outil, votre code l’exécute, le résultat revient dans le contexte, et le modèle réfléchit de nouveau. Le nom vient de l’article de 2022 *ReAct: Synergizing Reasoning and Acting* (Yao et al.). Aujourd’hui, l’appel d’outils natif des API de modèles fait l’essentiel du travail.

**Pourquoi ça marche.** Un raisonnement seul peut dériver vers des absurdités affirmées avec aplomb. Chaque résultat d’outil ramène le modèle à des preuves réelles.

```python
def run_tool(call):
    spec = TOOLS.get(call.name)
    if spec is None:
        return {"ok": False, "error": f"Aucun outil nommé {call.name}. Choisissez parmi {list(TOOLS)}."}
    try:
        args = spec.schema(**call.arguments)          # valider avant d'exécuter
        return {"ok": True, "data": spec.fn(**args.model_dump())}
    except Exception as e:                            # une erreur que le modèle peut corriger
        return {"ok": False, "error": f"{type(e).__name__}: {e}"}
```

**Où ça casse.** Le même appel répété à l’infini (ajoutez une limite d’étapes et détectez les répétitions), des outils ou arguments inventés (validez, et renvoyez l’erreur au modèle), et des résultats d’outils énormes qui noient le contexte (réduisez-les avant de les ajouter).

**À utiliser quand** le nombre d’étapes est petit et inconnu, et que chaque résultat change l’étape suivante.

## 2. Planifier puis exécuter

**L’idée.** Un planificateur transforme un objectif en liste d’étapes. Un exécuteur les réalise dans l’ordre. Si une étape échoue, le planificateur révise le reste du plan.

**Le détail clé :** le plan est une **donnée**, pas un paragraphe. Chaque étape a un identifiant, un outil, les étapes dont elle dépend et un statut.

```python
class Step(BaseModel):
    id: int
    action: str
    tool: str | None = None
    depends_on: list[int] = []
    status: Literal["pending", "running", "done", "failed"] = "pending"

plan = planner(goal, schema=Plan)
for step in plan.steps:
    result = executor(step, inputs=results_of(step.depends_on))  # une courte boucle ReAct
    if result.failed:
        plan = replanner(goal, plan, result)                     # réviser ce qui reste
```

**Où ça casse.** Quinze étapes pour un travail de trois, et des étapes floues comme « faire des recherches sur le sujet ». Demandez le plan le plus court, et exigez que chaque étape nomme un outil et un résultat vérifiable.

**À utiliser quand** la forme du travail est connue à l’avance, ou quand vous voulez montrer le plan à l’utilisateur avant de lancer quoi que ce soit.

## 3. Réflexion : brouillon, critique, correction

**L’idée.** Un générateur écrit un brouillon. Un critique le vérifie selon une grille. S’il échoue, le brouillon et les problèmes précis repartent pour une révision. On recommence, avec une limite stricte.

**L’ingrédient secret, c’est le critique.** Le même modèle avec le même prompt a tendance à approuver son propre travail. Rendez le critique différent : un autre prompt, un modèle plus fort, ou mieux encore, quelque chose de déterministe. Pour du code, le meilleur critique, c’est votre suite de tests.

```python
draft = generate(task)
for attempt in range(3):
    failures = run_tests(draft)              # un critique qu'on ne peut pas flatter
    if not failures:
        return draft
    draft = generate(task, previous=draft, issues=failures)
return flag_for_review(draft)                # ne jamais boucler sans fin
```

**À utiliser quand** la qualité compte plus que la vitesse, et que la réussite est vérifiable.

## 4. Routage : classer, puis spécialiser

**L’idée.** Une étape petite et rapide classe la demande et l’envoie à un spécialiste : son propre prompt, ses propres outils, parfois son propre modèle. En cas de faible confiance, on pose une question de clarification, jamais une réponse au hasard.

```python
route = router(message, schema=Route)        # catégorie + confiance
if route.category == "unclear" or route.confidence < 0.7:
    return ask_clarifying_question(message)
return SPECIALISTS[route.category](message, history)   # passer l'historique, pas seulement le dernier message
```

**Pourquoi je l’adore.** Le routage est un outil de qualité *et* de coût. Les demandes simples vont à un petit modèle ; seules les catégories difficiles paient pour le gros.

**À utiliser quand** vos demandes se rangent en types distincts et qu’un prompt géant se dégrade à chaque nouvelle règle.

## 5. Superviseur et workers

**L’idée.** Un superviseur découpe une grosse tâche, envoie des consignes ciblées à des agents workers (souvent en parallèle), puis combine leurs résultats. Les workers rendent compte au superviseur, pas entre eux.

```python
briefs = supervisor(task, schema=Delegations)
results = await asyncio.gather(*[WORKERS[b.worker].run(b.brief) for b in briefs.items])
return synthesize(task, results)             # réconcilier les contradictions explicitement
```

**L’étiquette d’avertissement.** Les systèmes multi-agents sont gourmands. L’équipe d’ingénierie d’Anthropic a indiqué que, dans son système de recherche, les agents utilisaient environ 4 fois plus de tokens qu’une conversation, et les configurations multi-agents environ 15 fois plus. N’utilisez ce pattern que si les sous-tâches sont grosses, séparables et que ça en vaut la peine. Et demandez aux workers de renvoyer des **preuves** (sources, résultats d’outils), pas seulement des conclusions, pour que l’erreur d’un worker ne devienne pas un fait pour le superviseur.

## Les combiner

Les vrais systèmes combinent les patterns. Un agent de support peut d’abord **router**, lancer une boucle **ReAct** dans le spécialiste facturation, et ajouter une étape de **réflexion** avant toute réponse qui parle d’argent. Apprenez chaque recette seule d’abord, et les combinaisons vous paraîtront évidentes.

## Les erreurs fréquentes

- **Des outils qui plantent.** Renvoyez des erreurs structurées pour que le modèle puisse se rattraper.
- **Un critique pom-pom girl.** S’il ne rejette jamais rien, ce n’est pas un critique.
- **Router sur le dernier message seulement.** Transmettez la conversation.
- **Du multi-agent pour une petite tâche.** La coordination peut coûter plus de tokens que le travail lui-même.

## Votre fiche récap

![Fiche récap : les cinq patterns essentiels, ReAct, planification, réflexion, routage, superviseur](/blog/agentic-patterns-02-five-core-patterns/recap.fr.jpg)

### Ce que vous avez appris

- ReAct ancre chaque étape de raisonnement dans un vrai résultat d’outil.
- Plan-and-execute fait du plan une structure de données qu’on peut inspecter et réviser.
- La réflexion ne marche qu’avec un critique capable de dire non, idéalement des tests.
- Le routage envoie chaque demande à un spécialiste, et économise de l’argent avec des modèles plus petits.
- Superviseur-workers répartit le travail en parallèle, avec un vrai coût en tokens.

### Exercice

Reprenez la boucle de 12 lignes de la [partie 1](/fr/blog/agentic-patterns-01-workflow-or-agent). Ajoutez un pattern à la fois : d’abord un routeur en entrée, puis une étape de réflexion à la sortie. Notez les étapes, les tokens et le taux de réussite sur 10 tâches de test après chaque changement.

## Allez plus loin avec le cours complet

Dans le **module 2** de [Design patterns agentiques](/fr/courses/agentic-design-patterns), vous construisez les cinq patterns sur le même projet de support, avec des outils typés, un critique basé sur les tests et des traces pour chaque exécution. Vous repartez avec un dépôt de départ que vous comprenez ligne par ligne.

**Prochain épisode :** six autres patterns à connaître, des chaînes de prompts au vote, de Reflexion au code comme action. Rendez-vous dans la partie 3.
