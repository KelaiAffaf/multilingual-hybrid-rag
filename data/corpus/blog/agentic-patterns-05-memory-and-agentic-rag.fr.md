---
title: "Patterns agentiques 05 : mémoire et RAG agentique, ce que votre agent sait et retient"
summary: Quatre types de mémoire, pourquoi la plupart des bugs de mémoire sont des bugs d’écriture, la recherche comme boucle notée plutôt qu’une seule étape, et comment éviter que les longues exécutions se noient dans leur propre historique.
date: 2026-10-16
time: 11:20
series: Design patterns agentiques
part: 5
tags: Agents IA, Design patterns, Mémoire, RAG, Ingénierie du contexte
cover: /blog/agentic-patterns-05-memory-and-agentic-rag/cover.fr.jpg
---

> Cette série est un avant-goût gratuit de mon cours **[Design patterns agentiques : de la boucle à la production](/fr/courses/agentic-design-patterns)**. Cet article couvre le module 5 : dans le cours, vous donnez à votre agent une mémoire d’une session à l’autre et une boucle de recherche qui vérifie ses propres résultats.

## Utile une fois, ou utile tous les jours ?

Un agent sans mémoire, c’est comme un tuteur brillant mais amnésique : génial pendant une heure, puis il faut tout lui réexpliquer le lendemain. La mémoire transforme une démo astucieuse en quelque chose vers quoi les gens reviennent. C’est aussi là que vivent certains des bugs les plus étranges.

![Quatre types de mémoire autour d’un gestionnaire, et le RAG agentique en boucle](/blog/agentic-patterns-05-memory-and-agentic-rag/diagram.fr.svg)

## Quatre types de mémoire

| Mémoire | Ce qu’elle contient | Où elle vit |
| --- | --- | --- |
| **De travail** | Tout ce que le modèle voit en ce moment | La fenêtre de contexte |
| **Épisodique** | Ce qui s’est passé lors des exécutions passées : « la dernière fois, on a fait X » | Des logs ou des résumés, retrouvés par date ou par similarité |
| **Sémantique** | Des faits : préférences, documents, profils | Une base de données ou un vector store |
| **Procédurale** | Comment faire : instructions, bons exemples | Le prompt système, versionné, et des exemples few-shot |

La mémoire de travail, c’est le bureau de ma [série AI Agents](/blog/ai-agents-04-scaling-ai-agents) (en anglais) : petit, précieux, et toujours en train de se remplir. Les trois autres sont des étagères. L’agent y prend ce dont il a besoin et le pose sur son bureau.

## La plupart des bugs de mémoire sont des bugs d’écriture

La lecture attire toute l’attention, mais le plus dur, c’est **l’écriture** : décider de ce qui mérite d’être retenu. Deux échecs classiques :

- **Tout enregistrer.** Chaque message devient un « souvenir », la recherche renvoie du bruit, et l’agent cite un détail sans rapport d’il y a trois semaines.
- **N’enregistrer rien d’utile.** L’agent « se souvient » que l’utilisateur a dit bonjour, et oublie qu’il est allergique... aux échéances le vendredi.

Une règle d’écriture règle les deux. Soyez explicite sur ce qui est enregistré :

```python
class MemoryNote(BaseModel):
    kind: Literal["preference", "fact", "decision"]
    text: str            # une phrase courte
    source_run: str      # d'où elle vient

def maybe_remember(conversation):
    notes = llm(EXTRACT_DURABLE_FACTS, conversation, schema=list[MemoryNote])
    for note in notes:
        if not already_known(note):
            store.save(note)
```

Et laissez les utilisateurs voir et modifier ce que l’agent retient d’eux. Ça crée de la confiance, et ils corrigeront vos bugs d’écriture gratuitement.

## RAG agentique : la recherche comme une boucle

Le RAG classique cherche une fois et répond, même quand les passages trouvés sont inutiles. Le RAG agentique fait de la recherche une étape que l’agent contrôle, avec une vérification à chaque stade :

1. **Reformuler la question.** Les utilisateurs demandent « et le deuxième ? ». Transformez ça en quelque chose de cherchable.
2. **Chercher** dans la bonne source : vecteurs, mots-clés, SQL ou web.
3. **Noter les résultats.** Sont-ils pertinents ? Y en a-t-il assez pour répondre ?
4. **Si c’est faible, recommencer :** reformuler, changer de source, ou admettre qu’on ne sait pas.
5. **Vérifier l’ancrage :** chaque affirmation de la réponse remonte-t-elle à un passage trouvé ?
6. **Répondre avec des citations.**

```python
query = rewrite(question, history)
for attempt in range(3):
    chunks = retrieve(query, source=pick_source(query))
    grade = llm(GRADE, question, chunks, schema=Grade)     # pertinent + suffisant ?
    if grade.enough:
        answer = llm(ANSWER_WITH_CITATIONS, question, chunks)
        if all_claims_grounded(answer, chunks):
            return answer
    query = rewrite(question, history, feedback=grade.missing)
return "Je n'ai pas trouvé cette information dans les documents. Voici ce que j'ai vérifié : ..."
```

Cette dernière ligne compte. « Je ne sais pas, et voici où j’ai cherché » vaut mieux qu’une réponse fausse et sûre d’elle, à chaque fois.

## La compaction du contexte pour les longues exécutions

Les agents qui tournent longtemps remplissent leur fenêtre de contexte. La compaction remplace les anciens échanges par un court résumé, en gardant les messages récents intacts. Un bon résumé conserve :

- l’objectif et ce que « terminé » veut dire
- les décisions prises, et pourquoi
- les questions encore ouvertes
- les identifiants exacts : numéros de commande, chemins de fichiers, noms
- les ressources déjà utilisées

Gardez tout l’historique dans un stockage, pour que l’agent puisse retrouver un vieux détail s’il en a besoin. Une mauvaise compaction perd justement le détail dont l’agent a besoin à l’étape 40.

## Les erreurs fréquentes

- **Un seul vector store pour tout.** Chaque type de mémoire a besoin de son stockage et de ses règles de lecture.
- **Pas de règle d’écriture.** La mémoire devient un tiroir à bazar.
- **Chercher une fois et répondre quand même.** Notez, recommencez, ou dites que vous ne savez pas.
- **Des résumés qui perdent les identifiants.** Gardez-les exacts.

## Votre fiche récap

![Fiche récap : mémoire et connaissance, de travail, épisodique, sémantique, procédurale, RAG agentique](/blog/agentic-patterns-05-memory-and-agentic-rag/recap.fr.jpg)

### Ce que vous avez appris

- Quatre mémoires : de travail, épisodique, sémantique, procédurale.
- La plupart des bugs de mémoire sont des bugs d’écriture : enregistrez exprès, et montrez aux utilisateurs leur mémoire.
- Le RAG agentique reformule, cherche, note, recommence et vérifie l’ancrage avant de répondre.
- La compaction garde les longues exécutions en vie : gardez les identifiants exacts et tout l’historique dans un stockage.

### Exercice

Prenez une application RAG que vous avez construite (ou celle de mon cours [Créer des applications LLM avec le RAG](/fr/courses/llm-apps-with-rag)). Ajoutez une étape de notation après la recherche et une réponse « non trouvé ». Lancez 20 questions, dont 5 auxquelles les documents ne répondent pas. Comptez combien de réponses fausses et sûres d’elles disparaissent.

## Allez plus loin avec le cours complet

Dans le **module 5** de [Design patterns agentiques](/fr/courses/agentic-design-patterns), vous ajoutez une mémoire épisodique et sémantique avec une règle d’écriture, construisez une boucle de recherche notée et ajoutez la compaction, pour que votre agent reste utile d’une session à l’autre.

**Prochain épisode, le final :** comment évaluer le chemin d’un agent, pas seulement sa réponse, et le runtime qui le garde en vie en production. Rendez-vous dans la partie 6.
