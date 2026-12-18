---
title: "IA, médecine et cerveau 02 : attention et mémoire, cerveau et transformers"
summary: Mémoire de travail et fenêtre de contexte, hippocampe et RAG, néocortex et poids du modèle. Comment le cerveau stocke ce qu’il apprend, comment un agent IA le fait, et ce que les développeurs peuvent emprunter.
date: 2026-10-25
time: 11:00
series: IA, médecine et cerveau
part: 2
tags: Neurosciences, Mémoire, Attention, Transformers, RAG
cover: /blog/ai-medicine-brain-02-attention-and-memory/cover.fr.jpg
---

> Partie 2 de **IA, médecine et cerveau**. Dans la [partie 1](/fr/blog/ai-medicine-brain-01-brain-inspired-networks), nous avons comparé les neurones. Comparons maintenant la mémoire et l’attention.

## Mêmes mots, machines différentes

L’IA a emprunté deux mots à la psychologie : **attention** et **mémoire**. Les mots se ressemblent. Les mécanismes, non. Voir la différence aide à concevoir de meilleurs agents, car le cerveau a résolu des problèmes de mémoire sur lesquels les agents butent encore.

![Les systèmes de mémoire du cerveau à côté de ceux d’un agent IA : mémoire de travail et fenêtre de contexte, hippocampe et RAG, néocortex et poids, plus deux formes d’attention](/blog/ai-medicine-brain-02-attention-and-memory/memory.fr.svg)

## Trois mémoires dans le cerveau

**La mémoire de travail : ce que vous retenez maintenant.** Vous gardez un numéro en tête le temps de le composer. La mémoire de travail est petite. Le psychologue Nelson Cowan l’estime à environ **quatre éléments** à la fois. Un élément peut être un chiffre, un mot ou un motif familier.

**L’hippocampe : apprendre vite les nouveaux épisodes.** L’hippocampe enregistre ce qui s’est passé aujourd’hui, vite, en une seule fois. Le célèbre patient Henry Molaison (connu sous le nom de H.M.) a perdu la plus grande partie de ses hippocampes lors d’une opération en 1953. Ensuite, il ne pouvait plus former de nouveaux souvenirs durables d’événements, mais il gardait ses souvenirs anciens et pouvait encore apprendre certains gestes.

**Le néocortex : un savoir lent et général.** Au fil des jours et des années, le savoir s’installe dans le néocortex. C’est là que vous savez ce qu’est un chat sans vous souvenir du jour où vous l’avez appris.

En 1995, McClelland, McNaughton et O’Reilly proposent la théorie des **systèmes d’apprentissage complémentaires** : l’hippocampe apprend vite, le néocortex apprend lentement, et l’hippocampe « rejoue » les expériences récentes, souvent pendant le sommeil, pour instruire le néocortex sans écraser les connaissances anciennes. Ce rejeu est une réponse au problème de l’[oubli catastrophique](/fr/glossary/catastrophic-forgetting) vu en partie 1.

## Trois mémoires dans un agent IA

Un agent LLM a une organisation étonnamment proche.

| Cerveau | Agent | Vitesse de mise à jour |
|---|---|---|
| Mémoire de travail | [Fenêtre de contexte](/fr/glossary/context-window) | À chaque tour |
| Hippocampe | Mémoire externe, [RAG](/fr/glossary/rag) | Quelques secondes |
| Néocortex | Poids du modèle | Seulement par entraînement ou [fine-tuning](/fr/glossary/fine-tuning) |

- **La fenêtre de contexte** est ce que le modèle voit maintenant. Elle est bien plus grande que quatre éléments, souvent des centaines de milliers de tokens, mais elle s’efface entre deux sessions si vous ne sauvegardez rien.
- **Une mémoire externe** (une base de données, des notes, une [base vectorielle](/fr/glossary/vector-database)) se met à jour vite et vit hors du modèle. Le RAG ramène les bons morceaux dans le contexte quand il le faut.
- **Les poids** contiennent le savoir général. Ils ne changent que si quelqu’un réentraîne le modèle.

La leçon du cerveau : **il faut un système rapide et un système lent.** Un agent qui n’utilise que son contexte oublie tout. Un agent qui veut mettre chaque nouveau fait dans ses poids est lent, coûteux, et risque d’oublier ses anciennes compétences.

## Deux formes d’attention

**L’attention du cerveau est sélective.** Vous suivez une voix dans une pièce bruyante et filtrez le reste. L’attention est une ressource limitée, et se concentrer a un coût : vous ratez ce que vous ne regardez pas.

**L’attention des transformers est tout avec tout.** Dans l’article de 2017 « Attention Is All You Need », chaque token calcule un score avec chaque autre token, puis fait un mélange pondéré. Rien n’est vraiment ignoré, c’est seulement peu pondéré. Cela coûte du calcul : doublez la longueur de l’entrée et le travail d’attention est environ multiplié par quatre.

Un long contexte pose un problème pratique. Des études comme « Lost in the Middle » (Liu et al., 2023) montrent que les modèles exploitent mieux l’information au début et à la fin d’un long prompt que celle enfouie au milieu. Plus de contexte ne veut pas dire plus de concentration.

## Ce que les développeurs peuvent emprunter

- **Gardez la mémoire de travail petite et propre.** Placez les instructions importantes au début ou à la fin. Retirez les sorties d’outils périmées.
- **Écrivez les choses.** Donnez aux agents une mémoire externe : notes, résumés, liste de tâches. C’est l’hippocampe de l’agent.
- **Consolidez.** Résumez régulièrement les longs historiques en notes courtes et durables, comme le cerveau pendant le sommeil.
- **Récupérez à la demande.** Ne bourrez pas le contexte. Cherchez et ramenez ce dont l’étape actuelle a besoin.

Ces idées rejoignent ce que j’enseigne dans [Build LLM Apps with RAG](/fr/courses/llm-apps-with-rag) et dans le [cours sur les agents IA](/fr/courses/ai-agents-build-and-evaluate).

### Ce que vous avez appris

- Le cerveau a une petite mémoire de travail, un hippocampe rapide et un néocortex lent.
- Un agent a une fenêtre de contexte, une mémoire externe et des poids.
- L’attention du cerveau sélectionne. Celle des transformers pèse tout avec tout.
- Les bons agents combinent mémoire rapide et mémoire lente et gardent un contexte ciblé.

### Exercice

Comptez les tokens d’une longue conversation avec un assistant grâce au [compteur de tokens](/fr/tools/token-counter). Puis écrivez-en un résumé de cinq lignes. Combien de tokens avez-vous économisés ? Ce résumé est la mémoire « consolidée » de votre agent.

## Dans la suite de la série

**Partie 3 : [l’IA en médecine aujourd’hui](/fr/blog/ai-medicine-brain-03-ai-in-medicine-today).** Imagerie, notes cliniques, recherche de médicaments : ce qui marche vraiment, et comment on le sait.
