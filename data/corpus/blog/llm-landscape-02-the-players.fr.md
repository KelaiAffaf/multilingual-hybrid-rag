---
title: "Le paysage des LLM 02 : les acteurs, labos fermés, poids ouverts et modèles régionaux"
summary: Qui fabrique les modèles que vous utilisez, en octobre 2026. Les labos frontière fermés, les familles open-weight, les modèles pensés pour l’arabe, ce que « open » veut vraiment dire, et pourquoi chaque labo sort trois tailles.
date: 2026-10-24
time: 11:50
series: Le paysage des LLM
part: 2
tags: LLM, Poids ouverts, Fournisseurs de modèles, Licences
cover: /blog/llm-landscape-02-the-players/cover.fr.jpg
---

> Partie 2 du **Paysage des LLM**. Dans la [partie 1](/fr/blog/llm-landscape-01-what-is-an-llm), on a ouvert la boîte. Maintenant : qui fabrique ces boîtes ?

## Retenez les familles, pas les numéros de version

Un conseil qui vous fera gagner du temps : n’apprenez pas les numéros de version par cœur. Ils changent trop vite. Entre le jour où ces lignes sont écrites et celui où vous les lisez, au moins un labo aura sorti quelque chose de nouveau.

Ce qui reste stable, ce sont les **familles** : qui les fabrique, à quel point elles sont ouvertes, et à quoi elles sont bonnes. C’est la carte qu’on dessine aujourd’hui. La photo date d’**octobre 2026** ; vérifiez toujours la page du modèle chez le fournisseur avant de décider.

![Les acteurs en octobre 2026 : labos frontière fermés, familles open-weight, modèles régionaux et arabes](/blog/llm-landscape-02-the-players/players.fr.svg)

## Les labos frontière fermés

Ces labos entraînent les plus grands modèles et les proposent via une API et leurs propres applications. Vous appelez le modèle ; vous ne le téléchargez jamais.

- **Anthropic : Claude.** Trois gammes principales : **Opus** (le plus capable), **Sonnet** (l’équilibre par défaut, apprécié pour le code et les agents) et **Haiku** (rapide et pas cher). La génération 5.5 est sortie en septembre et octobre 2026. Anthropic propose aussi une gamme **Fable**, plus capable.
- **OpenAI : GPT.** La famille GPT-6 est arrivée en septembre 2026, elle aussi en plusieurs gammes, du modèle haut de gamme au très bon marché, avec ChatGPT par-dessus.
- **Google : Gemini.** Les modèles Gemini 3.x Flash sont les chevaux de trait largement disponibles, multimodaux et à long contexte, et un nouveau modèle Gemini 4 a démarré en accès limité. Google fabrique aussi la famille ouverte Gemma (plus bas).
- **xAI : Grok.** La gamme Grok 4.x, disponible via l’API et dans X.

Leur point commun : les meilleurs résultats sur le raisonnement difficile et les benchmarks agentiques, une infrastructure gérée pour vous, et le moins de contrôle de votre côté. Vos données partent sur leurs serveurs, selon leurs conditions.

## Les familles open-weight

Ici, vous pouvez **télécharger les poids** et faire tourner le modèle sur votre matériel ou le cloud de votre choix. C’est là qu’une bonne partie de l’effervescence de 2025–2026 a eu lieu, avec des labos chinois en tête de nombreux classements open-weight.

- **Meta : Llama.** La famille qui a popularisé les poids ouverts. Llama 4.5 (juin 2026) a rafraîchi les modèles Llama 4. Meta a aussi lancé un modèle fermé : vérifiez quel produit vous utilisez vraiment.
- **Alibaba : Qwen.** Toutes les tailles, du petit modèle qui tourne sur un portable aux mixture-of-experts géants, beaucoup sous Apache 2.0. Un point de départ favori pour le fine-tuning, et solide dans de nombreuses langues, arabe compris.
- **DeepSeek.** Son modèle de raisonnement R1 a secoué l’industrie début 2025. La famille V4 utilise la licence permissive MIT et des prix d’API très bas.
- **Mistral.** Le labo européen, avec des modèles Apache 2.0 dans de nombreuses tailles et une API entreprise.
- **Z.ai : GLM** et **Moonshot : Kimi.** De très grands modèles ouverts orientés code agentique et tâches longues avec beaucoup d’outils. Kimi K3 (juillet 2026) a des poids ouverts à une échelle que seul un vrai cluster peut servir.
- **Google : Gemma.** De petits modèles ouverts et efficaces qui tournent en local.
- **AI2 : OLMo.** « Totalement ouvert » : poids, données d’entraînement et code d’entraînement sont publics. Idéal pour la recherche et l’enseignement.

Une remarque pratique : les plus grands modèles ouverts sont ouverts, mais pas *petits*. Un modèle de plusieurs milliers de milliards de paramètres demande une baie de GPU. « Ouvert » vous donne le droit de le faire tourner, pas le matériel.

## Les modèles régionaux et pensés pour l’arabe

Des gouvernements et des centres de recherche, surtout dans le Golfe, entraînent désormais des modèles où l’arabe est une langue de premier plan : **Jais** (Inception et MBZUAI, Émirats), **Falcon** et **Falcon-H1 Arabic** (TII, Émirats), **ALLaM** (désormais géré par HUMAIN, Arabie saoudite) et **Fanar** (QCRI, Qatar). Ils mènent sur beaucoup de tâches culturelles et linguistiques en arabe. La partie 4 leur est consacrée.

## Jusqu’où va « open » ?

« Open source » est employé un peu partout. En pratique, c’est un spectre :

![Le spectre de l’ouverture, de l’API fermée au totalement ouvert, et les gammes grand, moyen et petit de chaque labo](/blog/llm-landscape-02-the-players/open.fr.svg)

1. **API fermée.** Vous l’appelez, vous ne voyez jamais les poids.
2. **Poids ouverts, licence maison.** Téléchargeables, mais la licence peut restreindre l’usage : plafond d’utilisateurs, règles d’usage, attribution. La licence communautaire de Llama en est un exemple.
3. **Poids ouverts, licence standard.** Apache 2.0 ou MIT : usage commercial et modification permis, avec très peu de conditions.
4. **Totalement ouvert.** Poids, données et code d’entraînement.

**Votre règle :** lisez la licence avant de bâtir un produit sur un modèle. « Je l’ai trouvé sur Hugging Face » n’est pas une stratégie juridique.

### Fermé ou ouvert : les vrais compromis

| | API fermée | Poids ouverts |
| --- | --- | --- |
| **Capacité maximale** | Souvent devant sur les tâches les plus dures | Juste derrière, parfois au même niveau |
| **Contrôle des données** | Vos données vont chez le fournisseur | Elles restent sur vos serveurs |
| **Coût** | Paiement au token, rien à opérer | GPU à payer, et des gens pour les opérer |
| **Personnalisation** | Prompting, un peu de fine-tuning | Fine-tuning complet, tout est modifiable |
| **Stabilité** | Les modèles sont mis à jour ou retirés | Une version reste telle que vous l’avez téléchargée |

Beaucoup d’équipes utilisent les deux : un modèle frontière fermé pour les étapes les plus dures, un modèle ouvert pour les données privées ou les gros volumes.

## Chaque labo sort trois tailles

Regardez n’importe quelle famille et vous trouverez des gammes : **grand** (tâches les plus dures, plus lent, plus cher), **moyen** (le choix de tous les jours) et **petit** (rapide et pas cher pour les gros volumes). Même API, même format de prompt : changer tient en une ligne de code.

**Votre règle :** commencez par la gamme moyenne. Montez seulement pour les étapes que vos évals jugent trop dures ; descendez pour celles où le petit modèle passe encore. La partie 6 en fait une méthode.

## Les erreurs fréquentes

- **Choisir par fidélité à une marque.** Le meilleur modèle pour votre tâche change tous les quelques mois. Gardez un code indépendant du modèle.
- **« Ouvert » = gratuit.** Faire tourner un grand modèle ouvert coûte des GPU, du temps d’ingénierie et du monitoring.
- **Ignorer la licence.** Vérifiez l’usage commercial, les plafonds d’utilisateurs et les règles d’usage.
- **Ne tester que le haut de gamme.** La gamme moyenne ou petite suffit souvent, pour une fraction du prix.

## Votre fiche récap

![Fiche récap : les acteurs, labos fermés, poids ouverts, gammes, modèles arabes](/blog/llm-landscape-02-the-players/recap.fr.jpg)

### Ce que vous avez appris

- Quatre labos frontière fermés : Anthropic, OpenAI, Google, xAI.
- Des familles open-weight : Llama, Qwen, DeepSeek, Mistral, GLM, Kimi, Gemma, et OLMo, totalement ouvert.
- Des modèles pensés pour l’arabe existent : Jais, Falcon-H1 Arabic, ALLaM, Fanar.
- L’ouverture est un spectre. Lisez la licence.
- Chaque famille a des gammes grand, moyen et petit. Commencez au milieu.

### Exercice

Choisissez une tâche de votre travail. Prenez trois candidats : un modèle fermé de gamme moyenne, un modèle ouvert de votre choix et un petit modèle. Notez pour chacun : prix par million de tokens, licence, et où iraient vos données. Vous les testerez vraiment dans la partie 6.

## Dans la suite de la série

**Partie 3 : les types de modèles.** Modèles de raisonnement, petits modèles, multimodal, embeddings, mixture of experts, et pourquoi il ne faut pas envoyer un modèle de raisonnement trier vos mails.
