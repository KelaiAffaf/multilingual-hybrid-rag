---
title: "IA, médecine et cerveau 03 : l’IA en médecine aujourd’hui, ce qui marche vraiment"
summary: Imagerie, notes cliniques, recherche de médicaments, organisation des hôpitaux et chat patient. Où l’IA médicale a de vraies preuves, où elle reste une promesse, et l’échelle des preuves pour juger chaque annonce.
date: 2026-10-25
time: 12:00
series: IA, médecine et cerveau
part: 3
tags: IA médicale, Santé, Imagerie, Preuves, NLP clinique
cover: /blog/ai-medicine-brain-03-ai-in-medicine-today/cover.fr.jpg
---

> Partie 3 de **IA, médecine et cerveau**. Après le cerveau ([partie 1](/fr/blog/ai-medicine-brain-01-brain-inspired-networks), [partie 2](/fr/blog/ai-medicine-brain-02-attention-and-memory)), place à la clinique.
>
> Cet article est une ressource pédagogique pour les développeurs. Ce n’est pas un avis médical.

## Titres et preuves

« L’IA bat les médecins » fait un bon titre. La question utile est différente : **quelles sont les preuves ?** Un modèle qui réussit des questions d’examen a prouvé tout autre chose qu’un modèle qui a aidé de vrais patients dans un essai.

![Cinq domaines où l’IA aide la médecine, et l’échelle des preuves, du benchmark à la surveillance](/blog/ai-medicine-brain-03-ai-in-medicine-today/medicine.fr.svg)

## L’échelle des preuves

Utilisez cette échelle pour chaque annonce d’IA médicale.

1. **Benchmark.** Le modèle répond à des questions d’examen ou annote un jeu de données public. Rapide et peu coûteux. Dit peu de choses sur les vrais soins.
2. **Étude rétrospective.** Le modèle tourne sur des données passées d’un hôpital. Mieux, mais ces données ne ressemblent pas forcément aux patients de demain.
3. **Étude prospective.** Le modèle tourne sur de nouveaux patients, au fil de leur arrivée, en conditions réelles.
4. **Essai randomisé.** Des patients ou des centres sont tirés au sort pour une prise en charge avec ou sans IA, puis on compare les résultats. La preuve la plus solide.
5. **Surveillance après lancement.** On suit la performance dans le temps, car les hôpitaux, les appareils et les patients changent.

La plupart des articles sur l’IA médicale s’arrêtent à l’étape 1 ou 2. Peu atteignent l’étape 4.

## Domaine 1 : l’imagerie, les preuves les plus solides

L’imagerie médicale est le domaine le plus mûr. Les images sont numériques, annotées par des experts, et les réseaux convolutifs (partie 1) y excellent.

- **Autorisations.** La FDA américaine tient une liste publique des dispositifs médicaux intégrant de l’IA. Elle a dépassé **1 600 dispositifs** en 2026, et la plupart concernent la radiologie.
- **Premier système autonome.** En 2018, la FDA a autorisé IDx-DR (aujourd’hui LumineticsCore), le premier système d’IA autorisé à rendre une décision de dépistage de la rétinopathie diabétique sans qu’un spécialiste lise l’image.
- **Un essai randomisé à grande échelle.** L’essai suédois MASAI a randomisé plus de 100 000 femmes dans le dépistage du cancer du sein. Le dépistage assisté par IA a détecté **29 % de cancers en plus** (6,4 contre 5,0 pour 1 000 femmes) sans hausse des faux positifs, et a réduit de **44 %** la charge de lecture des radiologues (résultats publiés dans The Lancet Digital Health, 2025).

C’est l’étape 4 de l’échelle. Voilà à quoi ressemblent de bonnes preuves.

## Domaine 2 : notes cliniques et documentation

Les médecins passent une grande partie de leur journée à écrire. Deux usages progressent vite :

- **Les scribes ambiants** écoutent la consultation (avec consentement) et rédigent un brouillon de note que le médecin relit.
- **Le [NLP clinique](/fr/glossary/clinical-nlp)** extrait des données structurées du texte libre : médicaments, doses, diagnostics, dates.

Les premières études rapportent moins de temps passé à documenter et moins d’épuisement. Les preuves sont récentes et surtout aux étapes 2 et 3. Le risque est clair : un LLM peut écrire une note fluide avec une mauvaise dose. La partie 5 construit justement un petit pipeline d’extraction avec des évaluations.

## Domaine 3 : la recherche de médicaments

En 2024, Demis Hassabis et John Jumper ont partagé le prix Nobel de chimie pour **AlphaFold**, qui prédit la forme 3D d’une protéine à partir de sa séquence d’acides aminés, avec David Baker pour la conception de protéines. Des structures qui demandaient des années en laboratoire s’obtiennent en quelques minutes sur ordinateur.

Gardez l’échelle de temps en tête. Une structure prédite est un point de départ. Un nouveau médicament demande encore des années de laboratoire et d’essais cliniques.

## Domaine 4 : l’organisation des hôpitaux

Moins spectaculaire, souvent plus utile : prévoir l’occupation des lits, planifier, coder les actes pour la facturation, orienter les demandes. Ces tâches touchent rarement au diagnostic, le risque est donc plus faible et la valeur arrive plus vite.

## Domaine 5 : le chat patient

Les patients interrogent déjà des chatbots sur leurs symptômes. Les grands modèles réussissent bien les questions d’examen médical : Med-PaLM 2 de Google a atteint environ 86 % sur MedQA, un jeu de questions de type examen américain, en 2023. Mais un score d’examen, c’est l’étape 1 de l’échelle. Les vrais patients décrivent leurs symptômes de façon vague, oublient des détails, et ont besoin de quelqu’un qui remarque ce qu’ils n’ont pas dit. Cet usage demande de la prudence, des limites claires et un accès à un humain.

## Trois questions pour toute annonce d’IA médicale

1. **À quelle étape de l’échelle se situent les preuves ?**
2. **A-t-on testé sur des patients comparables à ceux qui seront servis ?** Un autre pays, hôpital, appareil ou une autre population peuvent changer les résultats.
3. **Que se passe-t-il en cas d’erreur ?** Un cancer manqué et un mauvais créneau de rendez-vous ne sont pas le même risque.

### Ce que vous avez appris

- On juge l’IA médicale sur ses preuves, du benchmark à l’essai randomisé puis à la surveillance.
- L’imagerie a les preuves les plus solides, dont un essai randomisé sur plus de 100 000 femmes.
- Notes cliniques et scribes progressent vite, avec des preuves récentes et de vrais risques.
- AlphaFold a changé la prédiction des structures de protéines, mais un médicament prend toujours des années.
- Un bon score à l’examen n’est pas un résultat clinique.

### Exercice

Trouvez une actualité sur l’IA médicale cette semaine. Placez ses preuves sur l’échelle. À laquelle des trois questions l’article répond-il, et laquelle évite-t-il ?

## Dans la suite de la série

**Partie 4 : [risques, biais et régulation](/fr/blog/ai-medicine-brain-04-risks-and-regulation).** Pourquoi un modèle qui marche dans un hôpital échoue dans un autre, et ce qu’attendent la FDA, l’AI Act européen et l’OMS.
