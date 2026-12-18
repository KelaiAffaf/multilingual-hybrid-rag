---
title: "Patterns agentiques 01 : workflow ou agent ? Montez l’échelle d’autonomie doucement"
summary: Avant de choisir un framework, choisissez un échelon. La plupart des problèmes se règlent avec un workflow, pas avec un agent. Comment faire la différence, et les trois questions à se poser avant de construire quoi que ce soit d’agentique.
date: 2026-10-16
time: 12:00
series: Design patterns agentiques
part: 1
tags: Agents IA, Design patterns, Workflows, Architecture
cover: /blog/agentic-patterns-01-workflow-or-agent/cover.fr.jpg
---

> Cette série est un avant-goût gratuit de mon cours **[Design patterns agentiques : de la boucle à la production](/fr/courses/agentic-design-patterns)**. Chaque article couvre un module. Le cours ajoute les projets complets, les revues de code et une suite d’évals que vous gardez.

## Un agent, ce n’est pas un trait de personnalité

Une confidence autour d’un très grand café : l’erreur la plus fréquente que je vois dans les projets d’agents n’est pas un bug. C’est une décision prise le premier jour. On ouvre un framework, on suit le tutoriel « créez votre premier agent », et trois semaines plus tard on a un système lent, coûteux et impossible à expliquer.

Le problème n’était pas le code. C’était l’échelon.

## L’échelle d’autonomie

![L’échelle d’autonomie, d’un appel unique au multi-agent, avec trois questions à se poser avant de construire un agent](/blog/agentic-patterns-01-workflow-or-agent/diagram.fr.svg)

Chaque système d’IA se situe quelque part sur une échelle. Chaque échelon ajoute des capacités, mais aussi du coût, de la latence et de nouvelles façons d’échouer :

| Échelon | Qui décide de l’étape suivante ? | Exemple |
| --- | --- | --- |
| **Appel unique** | Personne, il n’y a qu’une étape | Résumer cet e-mail |
| **Chaîne de prompts** | Votre code, dans un ordre fixe | Plan, puis brouillon, puis finition |
| **Workflow** | Votre code, avec des branches | Classer un ticket, puis utiliser le prompt adapté |
| **Agent** | Le modèle, une étape à la fois | Répondre à une question avec des outils de recherche, de lecture et de calcul |
| **Multi-agent** | Un modèle superviseur, sur plusieurs agents | Une équipe de recherche : chercheur, analyste, rédacteur |

Anthropic trace une frontière utile entre les échelons du milieu : dans un **workflow**, les LLM et les outils suivent des chemins de code que vous avez écrits ; dans un **agent**, le modèle dirige lui-même son processus et l’usage de ses outils. Les deux sont utiles. Mais la plupart des systèmes qui marchent bien en production sont des workflows avec quelques pièces agentiques, pas des agents totalement autonomes.

## Ce qu’est vraiment un agent

Retirez les frameworks, et un agent se résume à cette boucle :

```python
def run_agent(task, tools, max_steps=8):
    messages = [{"role": "user", "content": task}]
    for _ in range(max_steps):
        reply = llm(messages, tools=tools)
        messages.append(reply.message)
        if not reply.tool_calls:            # le modèle a décidé qu'il a fini
            return reply.text
        for call in reply.tool_calls:
            messages.append(run_tool(call))  # c'est votre code qui l'exécute, pas le modèle
    return hand_to_human(messages)           # plus d'étapes : on s'arrête poliment
```

Douze lignes. Tout le reste de cette série (planification, réflexion, routage, garde-fous, mémoire, évals) consiste à décider ce qui entre dans ces messages, quels outils existent et comment la boucle s’arrête.

Si vous avez lu ma [série AI Agents](/blog/ai-agents-01-what-is-an-ai-agent) (en anglais), c’est la même boucle. Ici, on monte d’un niveau : quelle forme de système construire autour ?

## Trois questions avant de construire un agent

Je me les pose avant d’écrire la moindre ligne. Si une réponse est « non », je construis d’abord un workflow.

1. **Pouvez-vous définir « terminé » ?** Si vous ne savez pas à quoi ressemble une tâche finie, l’agent non plus. Il s’arrêtera trop tôt, ou jamais.
2. **L’agent peut-il vérifier ses propres progrès ?** Des tests qui passent, une recherche qui renvoie des résultats, un total qui tombe juste. Sans signal, l’agent devine en boucle.
3. **Pouvez-vous vous permettre la pire exécution ?** Imaginez l’exécution où tout part de travers : 40 étapes, un mauvais appel d’outil, un utilisateur perdu. Est-elle bon marché et sans danger, ou coûteuse et irréversible ?

## Monter un échelon à la fois

La méthode qui fait économiser le plus d’argent est aussi la plus ennuyeuse :

1. **Mesurez la version simple.** Construisez l’échelon le plus bas qui pourrait marcher, et testez-le sur 20 exemples réels.
2. **Ajoutez un échelon** seulement là où la mesure montre un échec.
3. **Relancez vos évals.** La qualité a-t-elle assez progressé pour payer le coût et la latence en plus ?
4. **Gardez-le, ou redescendez.** La complexité se paie chaque jour : en débogage, en tokens et en nuits d’astreinte.

Un petit exemple : une boîte de support. Disons qu’un appel unique rédige de bonnes réponses pour la plupart des e-mails, et que vos tests montrent que les ratés sont les questions de facturation et les signalements de bugs. Pas besoin d’agent : il vous faut un **routeur** et deux prompts spécialisés. Seuls les signalements de bugs ont besoin de chercher dans les logs, donc seule cette branche devient un petit agent avec deux outils en lecture seule. Trois échelons, chacun justifié.

## Les erreurs fréquentes

- **Commencer tout en haut.** Du multi-agent d’abord, parce que la démo était impressionnante. Commencez en bas et méritez chaque échelon.
- **Appeler une chaîne un agent.** Si votre code décide de chaque étape, c’est un workflow. Et c’est un compliment.
- **Pas de sortie.** Chaque boucle a besoin d’une limite d’étapes et d’une façon polie de passer la main à un humain.
- **Choisir un framework avant un pattern.** Le framework doit implémenter votre conception, pas la choisir à votre place.

## Votre fiche récap

![Fiche récap : workflow ou agent, l’échelle d’autonomie, trois questions, monter avec des évals](/blog/agentic-patterns-01-workflow-or-agent/recap.fr.jpg)

### Ce que vous avez appris

- Les systèmes se situent sur une échelle : appel unique, chaîne, workflow, agent, multi-agent.
- Dans un workflow, votre code décide ; dans un agent, c’est le modèle.
- Trois questions d’abord : savez-vous définir « terminé », l’agent peut-il vérifier ses progrès, pouvez-vous vous permettre la pire exécution ?
- Montez un échelon à la fois, et seulement avec des évals qui prouvent que c’est nécessaire.

### Exercice

Choisissez une fonctionnalité IA que vous avez construite ou voulez construire. Décrivez-la au plus bas échelon qui pourrait marcher. Puis notez l’échec précis qui vous ferait monter d’un échelon. Si vous ne savez pas le nommer, restez où vous êtes.

## Allez plus loin avec le cours complet

Dans le **module 1** de [Design patterns agentiques](/fr/courses/agentic-design-patterns), vous construisez la même tâche de trois façons (un appel unique, une chaîne avec contrôles et un petit agent) et vous mesurez le coût, la latence et la qualité côte à côte. Vous repartez avec une checklist de décision utilisable dans n’importe quelle revue d’architecture.

**Prochain épisode :** les cinq patterns essentiels derrière la plupart des vrais agents, avec du code pour chacun. Rendez-vous dans la partie 2. Prévoyez un goûter, elle est longue.
