---
title: "Le paysage des LLM 06 : choisir le bon modèle pour votre projet"
summary: Le final de la série. Quatre questions qui réduisent le choix en quelques minutes, une routine d’éval qui tranche, le routage entre plusieurs modèles, et les leviers qui baissent la facture sans baisser la qualité.
date: 2026-10-24
time: 11:10
series: Le paysage des LLM
part: 6
tags: LLM, Choix de modèle, Coût, Routage, Production
cover: /blog/llm-landscape-06-choosing-a-model/cover.fr.jpg
---

> La dernière partie du **Paysage des LLM**. On a vu [ce que sont les LLM](/fr/blog/llm-landscape-01-what-is-an-llm), [qui les fabrique](/fr/blog/llm-landscape-02-the-players), [les types de modèles](/fr/blog/llm-landscape-03-kinds-of-models), [l’arabe et les dialectes](/fr/blog/llm-landscape-04-beyond-english) et [les benchmarks](/fr/blog/llm-landscape-05-reading-benchmarks). Place au choix.

## « Quel modèle dois-je utiliser ? »

C’est la question la plus fréquente en ingénierie IA, et la réponse honnête est : ça dépend, mais de quatre choses seulement. Répondez dans l’ordre, et vous passerez de cinquante candidats à deux ou trois en quelques minutes. Ensuite, vos évals tranchent.

![Choisir un modèle en quatre questions : confidentialité des données, difficulté, volume et latence, langue et fichiers, puis éval et garder le moins cher qui passe](/blog/llm-landscape-06-choosing-a-model/choose.fr.svg)

## Question 1 : les données peuvent-elles quitter vos serveurs ?

Dossiers médicaux, documents juridiques, données clients sous contrat strict, travail gouvernemental : parfois, la réponse est non.

- **Non :** il vous faut des **poids ouverts, auto-hébergés** (ou un fournisseur qui fait tourner des modèles ouverts dans votre environnement). Les familles Qwen, Gemma, Mistral, Llama et DeepSeek ont toutes des options. Dimensionnez le matériel avant de promettre quoi que ce soit.
- **Oui, sous conditions :** vérifiez les conditions du fournisseur. Beaucoup proposent des garanties de non-entraînement, un hébergement régional et zéro conservation des données sur les offres entreprise.
- **Oui :** toute la carte s’offre à vous.

## Question 2 : la tâche est-elle difficile et en plusieurs étapes ?

- **Difficile** veut dire agents, code complexe, analyse de nombreux documents, plans en plusieurs étapes. Commencez par une **gamme frontière grande ou moyenne**, éventuellement avec le raisonnement activé.
- **Pas difficile** veut dire une étape claire : classer, extraire des champs, résumer, traduire, répondre à partir d’un contexte fourni. Un petit ou moyen modèle suffit généralement.

## Question 3 : gros volume ou temps réel ?

Des millions d’appels par mois, ou des réponses en moins d’une seconde ?

- **Oui :** la **petite gamme** d’une famille frontière, ou un petit modèle ouvert. La latence et le coût dominent.
- **Non :** vous avez de la marge pour payer la qualité.

## Question 4 : langue, fichiers ou voix ?

- **Langue :** arabe, darija, français ? Lancez votre jeu de test en dialecte de la partie 4.
- **Fichiers :** PDF scannés, images, graphiques ? Il vous faut un bon modèle multimodal ; testez sur vos vrais documents.
- **Taille du contexte :** des contrats entiers ou des bases de code en une requête ? Vérifiez la fenêtre de contexte, et testez si la qualité tient à cette longueur.
- **Voix :** vérifiez la qualité de transcription sur les accents de vos utilisateurs.

## Ensuite : laissez les évals décider

Les quatre questions donnent une liste courte. Votre jeu d’éval désigne le gagnant :

1. **Lancez vos 20 à 50 vraies tâches** sur chaque modèle retenu, plusieurs fois chacune.
2. **Notez qualité, coût par tâche et latence** côte à côte.
3. **Essayez une taille en dessous** de votre favori. S’il passe encore, prenez-le.
4. **Gardez le modèle le moins cher qui passe**, et notez pourquoi. Au prochain trimestre, vous relancerez le même test sur les nouveaux modèles.

**Votre règle :** les modèles se remplacent. Rendez le changement facile : prompts dans des fichiers, appels aux modèles via une seule fonction interne, jeu d’éval dans votre dépôt.

## Utiliser plusieurs modèles

Les meilleurs systèmes en production utilisent rarement un seul modèle.

![Router les demandes selon leur difficulté vers des petits ou grands modèles, et quatre leviers de coût : cache de prompt, API batch, contexte plus court, modèle plus petit](/blog/llm-landscape-06-choosing-a-model/route.fr.svg)

### Router selon la difficulté

Un **routeur** (un petit modèle ou de simples règles) examine chaque demande :

- **Facile** → petit modèle : rapide et pas cher.
- **Difficile** → grand modèle : plus lent, plus fort.
- **Incertain** → poser une question de clarification plutôt que deviner.

Tracez chaque décision de routage et incluez des cas de routage dans vos évals. Un mauvais routeur envoie en silence les questions difficiles au petit modèle.

### Jouez sur les leviers de coût

- **Le cache de prompt.** Si beaucoup de requêtes partagent un long préfixe (prompt système, documents, définitions d’outils), les fournisseurs peuvent le mettre en cache et facturer beaucoup moins la partie répétée. Mettez le contenu stable en premier.
- **Les API batch.** Pas urgent ? Les jobs en batch coûtent souvent environ moitié prix et reviennent en quelques heures.
- **Un contexte plus court.** N’envoyez que l’utile. La recherche ciblée vaut mieux que tout coller.
- **Un modèle plus petit.** Si les évals passent encore, c’est le levier le moins cher de tous.

## Un exemple concret

Imaginons un assistant de support pour un site e-commerce algérien :

1. **Les données peuvent sortir ?** Oui, avec un accord de non-entraînement. Les modèles en API sont permis.
2. **Difficile ?** Surtout non : suivi de commande, politique de retour. Quelques réclamations complexes.
3. **Volume ?** Des milliers de discussions par jour, réponses rapides. Petite gamme pour la plupart.
4. **Langue ?** Darija, français, arabizi. On lance le jeu de test en dialecte.

Résultat : un petit modèle rapide pour les questions courantes, un routage vers un modèle moyen pour les réclamations et remboursements, une recherche dans les pages de politique, et un passage à un humain pour tout ce qui touche à l’argent. Le jeu d’éval contient 50 vrais messages en darija et en français, relancés à chaque changement de modèle.

## Les erreurs fréquentes

- **Choisir avant de définir la tâche.** Écrivez d’abord les 20 tâches.
- **Un modèle pour tout.** Routez.
- **Ignorer le coût total.** Le coût par tâche *réussie*, pas par token.
- **Le nom du modèle en dur partout.** Une fonction, une ligne de configuration.

## Votre fiche récap

![Fiche récap : choisir un modèle, confidentialité, difficulté, volume, langue, évals, routage, leviers de coût](/blog/llm-landscape-06-choosing-a-model/recap.fr.jpg)

### Ce que vous avez appris

- Quatre questions réduisent le choix : confidentialité, difficulté, volume, langue et fichiers.
- Votre jeu d’éval désigne le gagnant : qualité, coût et latence côte à côte.
- Essayez une taille en dessous, et gardez le moins cher qui passe.
- Routez selon la difficulté et tracez chaque route.
- Cache, batch, contexte plus court et modèles plus petits baissent la facture.

### Exercice, le final de la série

Choisissez une vraie fonctionnalité. Répondez par écrit aux quatre questions, retenez trois modèles et lancez votre jeu d’éval dessus. Rédigez une note de décision d’une page : le gagnant, le second, le coût par tâche réussie, et la date du prochain test. Cette page vaut plus en entretien que n’importe quel certificat.

## Merci d’avoir lu la série

Six parties, douze schémas et beaucoup de café. Si elle vous a aidé, partagez-la avec quelqu’un qui demande sans arrêt « quel modèle utiliser ? ».

## Pour aller plus loin

Prêt à construire ? Mon cours **[Créer des applications LLM avec le RAG](/fr/courses/llm-apps-with-rag)** vous emmène du choix du modèle à une application déployée, et **[Les LLM pour l’arabe et la darija](/fr/courses/llms-for-arabic-and-darija)** se concentre sur nos langues. Vous ne savez pas par où commencer ? Les [parcours](/fr/paths) vous orientent, et le [cours gratuit](/fr/free-class) est une bonne première heure.
