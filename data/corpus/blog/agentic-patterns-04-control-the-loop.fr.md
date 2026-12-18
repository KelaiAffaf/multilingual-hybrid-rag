---
title: "Patterns agentiques 04 : garder la boucle dans les clous, garde-fous, humains et budgets"
summary: Un agent avec des outils peut faire de vrais dégâts. Des garde-fous à trois endroits, un humain aux moments irréversibles, des budgets dans le code, et le modèle de sécurité que tout créateur d’agents devrait connaître.
date: 2026-10-16
time: 11:30
series: Design patterns agentiques
part: 4
tags: Agents IA, Design patterns, Sécurité, Garde-fous, Humain dans la boucle
cover: /blog/agentic-patterns-04-control-the-loop/cover.fr.jpg
---

> Cette série est un avant-goût gratuit de mon cours **[Design patterns agentiques : de la boucle à la production](/fr/courses/agentic-design-patterns)**. Cet article couvre le module 4 : dans le cours, vous ajoutez toute la couche de contrôle à votre agent et vous en faites une revue de sécurité.

## Un prompt, c’est un souhait

Écrire « ne supprime jamais les données clients » dans un prompt système donne une impression de sécurité. Ce n’en est pas. Le modèle suit les instructions la plupart du temps, ce qui est une qualité charmante pour un assistant d’écriture, et terrible pour un système de permissions.

Voici donc la règle de tout cet article : **les règles vivent dans le code, pas dans le prompt.** Le prompt explique. Le code fait respecter.

![Garde-fous en entrée, sur les actions et en sortie, validation humaine et budgets](/blog/agentic-patterns-04-control-the-loop/diagram.fr.svg)

## Des garde-fous à trois endroits

Imaginez trois points de contrôle autour de la boucle :

| Point de contrôle | Ce qu’il vérifie | Outils habituels |
| --- | --- | --- |
| **Garde d’entrée** | Avant que l’agent voie la demande : tentatives d’injection, données personnelles, hors-sujet | Règles, petits classifieurs |
| **Garde d’action** | Avant chaque appel d’outil : permissions, listes autorisées, budgets, limites de débit | Du code simple, des tables de règles |
| **Garde de sortie** | Avant que l’utilisateur voie la réponse : règles, format, ancrage dans les sources | Validation de schéma, contrôles, un petit juge |

Les garde-fous doivent être **rapides et peu coûteux**. Quand c’est possible, lancez-les en parallèle de l’agent pour qu’ils n’ajoutent aucune attente.

La garde d’action est celle qu’on oublie, et celle qui compte le plus :

```python
POLICY = {
    "search_orders": {"mode": "read"},
    "issue_refund":  {"mode": "write", "needs_approval": True, "max_amount": 200},
    "delete_account": {"mode": "forbidden"},
}

def guard(call, user):
    rule = POLICY.get(call.name)
    if rule is None or rule["mode"] == "forbidden":
        return Block(f"{call.name} n'est pas autorisé pour cet agent.")
    if not user.can(call.name):
        return Block("Cet utilisateur n'a pas ce droit.")
    if call.name == "issue_refund" and call.arguments["amount"] > rule["max_amount"]:
        return NeedsHuman("Remboursement au-dessus de la limite automatique.")
    if rule.get("needs_approval"):
        return NeedsHuman("Action d'écriture : demander d'abord.")
    return Allow()
```

## Un humain aux moments irréversibles

Paiements, suppressions, e-mails aux clients : tout ce qu’on ne peut pas annuler passe par une validation humaine, au moins jusqu’à ce que la production prouve que l’agent s’en sort bien.

L’astuce, c’est de construire la pause comme une **interruption, pas une attente** :

1. L’agent propose l’action.
2. Votre code **enregistre un checkpoint** de tout l’état, avec un identifiant d’exécution.
3. Une personne reçoit une notification : valider, modifier ou refuser.
4. Des heures ou des jours plus tard, l’exécution **reprend depuis le checkpoint** grâce à son identifiant.

Rien n’attend en mémoire. Si un serveur redémarre entre-temps, rien n’est perdu. Ensuite, quand vos traces montrent que l’agent est fiable, vous assouplissez les validations un type d’action à la fois.

## Des budgets : plus d’une façon de s’arrêter

Chaque boucle a besoin de plusieurs sorties, appliquées dans le code :

- **Un nombre maximum d’étapes**, par exemple 8 ou 15 selon la tâche
- **Un budget de tokens** par exécution
- **Un délai maximum** pour toute l’exécution, et pour chaque appel d’outil
- **Un plafond de coût** par exécution, en argent réel
- **La détection de boucles :** le même outil avec les mêmes arguments deux fois de suite, c’est un signal d’alerte

Et décidez de ce qui se passe quand une limite est atteinte : un résultat partiel avec un avertissement clair, jamais un plantage, et jamais le silence.

## La « lethal trifecta »

Le chercheur en sécurité Simon Willison a donné un nom à la combinaison qui transforme un agent en fuite de données. La **lethal trifecta** (le trio fatal), c’est un agent qui a les trois à la fois :

1. **Un accès à des données privées** (vos e-mails, votre base de données, vos fichiers)
2. **Une exposition à du contenu non fiable** (pages web, documents envoyés, e-mails reçus)
3. **Un moyen de communiquer vers l’extérieur** (envoyer des e-mails, appeler des URL, même afficher un lien d’image)

Avec les trois, une instruction cachée dans un document peut pousser l’agent à lire quelque chose de privé et à l’envoyer dehors. J’ai montré à quel point une phrase cachée prend facilement le contrôle dans [I Tricked My Own AI Agent](/blog/i-tricked-my-own-ai-agent) (en anglais).

La solution la plus fiable est architecturale : **retirez un des trois.** Un agent qui lit des pages web non fiables ne devrait pas avoir aussi accès aux dossiers clients et à un outil d’envoi d’e-mails. Séparez-le en deux agents avec des permissions différentes, ou mettez une validation humaine sur la sortie vers l’extérieur.

## Les erreurs fréquentes

- **Les règles de sécurité seulement dans le prompt.** Faites-les respecter dans la garde d’action.
- **Une attente bloquante pour la validation.** Utilisez des checkpoints et une reprise par identifiant.
- **Un seul budget.** Étapes, tokens, temps et argent attrapent chacun des échecs différents.
- **Les trois éléments du trio fatal dans un seul agent.** Retirez-en un.

## Votre fiche récap

![Fiche récap : contrôler la boucle, garde-fous, validations humaines, budgets, lethal trifecta](/blog/agentic-patterns-04-control-the-loop/recap.fr.jpg)

### Ce que vous avez appris

- Les règles vivent dans le code. Le prompt explique, le code fait respecter.
- Protégez l’entrée, chaque action et la sortie.
- Les actions irréversibles passent par une validation humaine, construite comme une interruption avec checkpoints.
- Les budgets ont besoin de plusieurs sorties : étapes, tokens, temps, coût et détection de boucles.
- Données privées + contenu non fiable + communication externe = lethal trifecta. Retirez-en un.

### Exercice

Listez tous les outils que votre agent peut appeler. Marquez chacun en lecture, écriture ou interdit, et écrivez la table de règles dans le code. Puis cherchez les trois éléments du trio fatal dans votre agent. S’ils y sont tous, décidez lequel vous retirez.

## Allez plus loin avec le cours complet

Dans le **module 4** de [Design patterns agentiques](/fr/courses/agentic-design-patterns), vous ajoutez à votre agent des garde-fous en entrée, sur les actions et en sortie, une validation humaine avec checkpoints et des budgets, puis vous faites une revue de sécurité complète avec le trio fatal.

**Prochain épisode :** la mémoire et le RAG agentique, ou comment votre agent reste utile d’une conversation à l’autre. Rendez-vous dans la partie 5.
