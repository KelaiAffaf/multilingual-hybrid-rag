---
title: "20 concepts d’ingénierie agentique que tout ingénieur IA devrait connaître"
summary: La carte derrière tout agent IA fiable. Vingt concepts en cinq familles, de la boucle d’agent et l’appel d’outils au contexte, à la coordination, à la sécurité et à la production, chacun avec un schéma et une règle à appliquer dès cette semaine.
date: 2026-10-23
time: 09:00
tags: Agents IA, Ingénierie agentique, Architecture, Production, Carrière
cover: /blog/agentic-engineering-20-concepts/cover.fr.jpg
---

> Vous voulez construire tout ça, étape par étape ? Mon cours **[Design patterns agentiques : de la boucle à la production](/fr/courses/agentic-design-patterns)** transforme cette carte en sept modules pratiques.

## Le prompting vous donne une démo. L’ingénierie vous donne un produit.

Appeler un modèle, c’est facile. Faire un agent qui fait la bonne chose le lundi matin, avec de vrais utilisateurs, de vrais outils et une vraie facture, c’est un autre métier. Ce métier a maintenant un nom : **l’ingénierie agentique**.

Le vocabulaire bouge vite, et chaque framework renomme les mêmes idées. Voici donc la carte que j’utilise. Vingt concepts, regroupés en cinq familles. Pour chacun : une définition simple, pourquoi c’est important, et une règle à appliquer dès cette semaine.

Prenez un café. Six schémas vous attendent.

![Les 20 concepts d’ingénierie agentique en cinq familles : le cœur de l’agent, contexte et mémoire, coordination, contrôle et sécurité, production](/blog/agentic-engineering-20-concepts/map.fr.svg)

## Famille 1 : le cœur de l’agent

C’est le moteur : la boucle, les mains, le contrat et le savoir-faire.

![Le cœur de l’agent : la boucle avec appels d’outils, les skills chargés à la demande, et les sorties structurées validées par un schéma](/blog/agentic-engineering-20-concepts/core.fr.svg)

### 1. La boucle d’agent

**Ce que c’est.** Le modèle lit l’objectif et le contexte, décide d’une action, votre code exécute cette action, et le résultat revient dans le contexte. On recommence jusqu’à ce que l’objectif soit atteint ou qu’une limite soit touchée. C’est le pattern ReAct (Yao et al., 2022) : raisonner, agir, observer.

**Pourquoi c’est important.** Chaque framework d’agents, c’est cette boucle avec des pièces en plus. Une fois que vous savez l’écrire en une douzaine de lignes, plus aucun framework n’est magique.

**Votre règle.** Chaque boucle a une limite d’étapes et une façon claire de s’arrêter. Un agent sans sortie, c’est une facture sans plafond.

### 2. L’appel d’outils

**Ce que c’est.** Vous décrivez des outils au modèle (un nom, une description, un schéma JSON pour les arguments). Le modèle répond par une demande structurée d’en appeler un. C’est **votre code** qui exécute l’appel, jamais le modèle.

**Pourquoi c’est important.** Les outils sont la façon dont un agent touche le monde : recherche, bases de données, e-mails, code. La plupart des bugs « l’agent est bête » sont en fait des bugs « la description de l’outil est floue ».

**Votre règle.** Validez les arguments avant d’exécuter quoi que ce soit, et renvoyez des erreurs exploitables : `"Aucune commande 4471. Vouliez-vous dire 4417 ?"` vaut mieux qu’une stack trace.

### 3. Les sorties structurées

**Ce que c’est.** Le modèle renvoie des données dans une forme fixe (du JSON conforme à un schéma) au lieu de prose libre. Votre code les valide avec une bibliothèque comme Pydantic ou JSON Schema. Beaucoup d’API proposent aussi un mode structuré natif qui contraint la sortie.

**Pourquoi c’est important.** Le reste de votre système, c’est du code, et le code a besoin d’entrées prévisibles. Un schéma transforme « le modèle a dit quelque chose » en « le modèle a renvoyé une `Invoice` avec ces sept champs ».

**Votre règle.** Valider, puis faire confiance. En cas d’échec, un seul nouvel essai avec l’erreur de validation, puis un échec bien visible.

### 4. Les skills d’agent

**Ce que c’est.** Un savoir-faire empaqueté que l’agent charge seulement quand il en a besoin : un dossier avec un `SKILL.md` (les instructions), des scripts et des fichiers de référence. Seul un court index (nom + quand l’utiliser) reste en permanence dans le contexte.

**Pourquoi c’est important.** Vous pouvez donner cinquante procédures à un agent sans entasser cinquante pages dans chaque prompt. J’en parle dans [Agent Skills](/blog/ai-agents-06-agent-skills) (en anglais).

**Votre règle.** Si vous collez les mêmes instructions dans vos prompts plus de deux fois, c’est un skill.

## Famille 2 : contexte et mémoire

Le modèle ne connaît que ce qui est devant lui à cette étape. Cette famille décide de ce que c’est.

![L’ingénierie du contexte comme fenêtre budgétée, la compaction des longues exécutions, trois types de mémoire, et le RAG agentique en boucle notée](/blog/agentic-engineering-20-concepts/context.fr.svg)

### 5. L’ingénierie du contexte

**Ce que c’est.** Choisir ce qui entre dans la [fenêtre de contexte](/fr/glossary/context-window) à chaque étape : prompt système, index des skills, notes de mémoire, documents trouvés, échanges récents, résultats d’outils. Et ce qui reste dehors.

**Pourquoi c’est important.** La plupart des problèmes de qualité d’un agent sont des problèmes de contexte déguisés. Trop peu, et le modèle devine. Trop, et la ligne importante se noie, et chaque token se paie.

**Votre règle.** Traitez la fenêtre comme un budget, et laissez toujours de la place pour le prochain résultat d’outil.

### 6. La compaction du contexte

**Ce que c’est.** Quand une longue exécution remplit la fenêtre, on remplace les anciens échanges par un court résumé et on garde les échanges récents intacts.

**Pourquoi c’est important.** Les agents qui tournent longtemps meurent de leur propre historique. Un bon résumé les garde en vie pendant des centaines d’étapes.

**Votre règle.** Un résumé garde l’objectif, les décisions et leurs raisons, les questions ouvertes, et les **identifiants exacts** (numéros de commande, chemins de fichiers, noms). Gardez tout l’historique dans un stockage pour que l’agent puisse retrouver un vieux détail.

### 7. La mémoire

**Ce que c’est.** Ce que l’agent garde d’une session à l’autre. Trois types utiles : **épisodique** (ce qui s’est passé), **sémantique** (faits, préférences, documents) et **procédurale** (comment faire, souvent des prompts et des skills).

**Pourquoi c’est important.** La mémoire transforme une démo astucieuse en quelque chose vers quoi les gens reviennent.

**Votre règle.** La plupart des bugs de mémoire sont des bugs d’écriture. Enregistrez exprès, avec une règle explicite, jamais « tout », et laissez les utilisateurs voir et modifier ce que l’agent retient.

### 8. Le RAG agentique

**Ce que c’est.** Un [RAG](/fr/glossary/rag) où la recherche est une boucle que l’agent contrôle : reformuler la question, chercher dans la bonne source, **noter** les résultats, recommencer s’ils sont faibles, et vérifier que chaque affirmation remonte à un passage.

**Pourquoi c’est important.** Le RAG classique cherche une fois et répond quand même, même quand les passages sont inutiles. C’est de là que viennent les réponses fausses et sûres d’elles.

**Votre règle.** Ajoutez une réponse « non trouvé ». « Je n’ai pas trouvé, voici où j’ai cherché » vaut mieux qu’une réponse fausse, à chaque fois.

## Famille 3 : la coordination

Qui décide de l’étape suivante : votre code, un modèle, ou une équipe de modèles ?

![L’échelle d’autonomie de l’appel unique au multi-agent, la planification avec replanification, superviseur et workers, et les protocoles MCP et A2A](/blog/agentic-engineering-20-concepts/coordination.fr.svg)

### 9. Workflow ou agent

**Ce que c’est.** Dans un **workflow**, votre code décide des étapes et le modèle les remplit. Dans un **agent**, c’est le modèle qui décide de l’étape suivante. Entre les deux, une échelle : appel unique, workflow, agent, multi-agent. Voir l’[entrée du glossaire](/fr/glossary/workflow-vs-agent).

**Pourquoi c’est important.** Chaque échelon ajoute des capacités, mais aussi du coût, de la latence et du risque. Beaucoup d’« agents » en production sont des workflows, et c’est un compliment.

**Votre règle.** Commencez au plus bas échelon qui peut marcher, et montez seulement quand une éval prouve que c’est nécessaire. J’y consacre tout un article : [Workflow ou agent ?](/fr/blog/agentic-patterns-01-workflow-or-agent)

### 10. La planification

**Ce que c’est.** Un planificateur transforme un objectif en liste d’étapes, un exécuteur les réalise, et un replanificateur révise la suite quand une étape échoue.

**Pourquoi c’est important.** La planification rend les longues tâches visibles et vérifiables. Vous pouvez montrer le plan à l’utilisateur avant de lancer quoi que ce soit.

**Votre règle.** Le plan est une **donnée**, pas un paragraphe : chaque étape a un identifiant, un outil, ses dépendances et un statut.

### 11. L’orchestration multi-agent

**Ce que c’est.** Un superviseur découpe une grosse tâche, envoie des consignes ciblées à des agents workers (souvent en parallèle), puis combine leurs résultats.

**Pourquoi c’est important.** Ça aide quand les sous-tâches sont grosses et séparables. C’est aussi coûteux : l’équipe d’ingénierie d’Anthropic a indiqué que son système de recherche multi-agent utilisait environ 15 fois plus de tokens qu’une conversation.

**Votre règle.** Demandez aux workers des **preuves** (sources, résultats d’outils), pas seulement des conclusions, pour que l’erreur d’un worker ne devienne pas un fait pour le superviseur.

### 12. Les protocoles d’agents : MCP et A2A

**Ce que c’est.** [MCP](/fr/glossary/mcp) (Model Context Protocol) est une façon standard de connecter un agent à des outils et des données. [A2A](/fr/glossary/a2a) (Agent2Agent) est une façon standard pour des agents de parler à d’autres agents.

**Pourquoi c’est important.** Écrivez un serveur d’outils une fois, et tout agent compatible peut l’utiliser. Je compare les options dans [MCP, A2A, ACP, and APIs](/blog/ai-agents-02-mcp-a2a-acp-apis) (en anglais).

**Votre règle.** Un protocole est une porte, pas un verrou. Chaque serveur MCP que vous branchez est du code auquel vous confiez les permissions de votre agent. Relisez-le comme une dépendance.

## Famille 4 : contrôle et sécurité

Un agent avec des outils peut faire de vrais dégâts. Cette famille garde la boucle dans les clous.

![Garde-fous en entrée, sur les actions et en sortie, un checkpoint avec validation humaine, un sandbox au moindre privilège, et le trio fatal](/blog/agentic-engineering-20-concepts/safety.fr.svg)

### 13. Les garde-fous

**Ce que c’est.** Des [contrôles](/fr/glossary/guardrails) à trois endroits : sur l’**entrée** (tentatives d’injection, données personnelles, hors-sujet), sur chaque **action** (permissions, listes autorisées, limites) et sur la **sortie** (règles, format, ancrage dans les sources).

**Pourquoi c’est important.** Écrire « ne supprime jamais les données clients » dans un prompt donne une impression de sécurité. Ce n’en est pas. Le modèle suit les instructions la plupart du temps, ce qui est charmant pour écrire et terrible pour des permissions.

**Votre règle.** Les règles vivent dans le code, pas dans le prompt. Le prompt explique, le code fait respecter.

### 14. L’humain dans la boucle

**Ce que c’est.** Pour les actions irréversibles (payer, supprimer, écrire aux clients), l’agent propose, votre code enregistre un checkpoint, une personne valide, modifie ou refuse, et l’exécution reprend.

**Pourquoi c’est important.** Vous pouvez mettre des agents dans de vrais processus avant de leur faire totalement confiance, puis assouplir les validations un type d’action à la fois, quand vos traces le justifient.

**Votre règle.** Construisez la pause comme une **interruption, pas une attente** : enregistrez l’état avec un identifiant d’exécution et reprenez des heures ou des jours plus tard. Rien n’attend en mémoire.

### 15. L’injection de prompt et le trio fatal

**Ce que c’est.** L’[injection de prompt](/fr/glossary/prompt-injection), c’est du texte caché dans un contenu que l’agent lit (une page web, un document, un e-mail) qui essaie de lui donner de nouvelles instructions. Simon Willison a nommé la combinaison dangereuse **lethal trifecta** (le trio fatal) : un accès à des données privées, une exposition à du contenu non fiable, et un moyen d’envoyer des données vers l’extérieur.

**Pourquoi c’est important.** Avec les trois, une seule phrase cachée peut pousser un agent à lire quelque chose de privé et à l’envoyer dehors. J’ai montré à quel point c’est facile dans [I Tricked My Own AI Agent](/blog/i-tricked-my-own-ai-agent) (en anglais).

**Votre règle.** Deux au plus, jamais les trois. Retirez un élément dès la conception : séparez l’agent en deux, ou mettez un humain sur la sortie.

### 16. Le sandboxing et le moindre privilège

**Ce que c’est.** Exécuter le code écrit par l’agent dans un conteneur isolé, sans secrets, avec un réseau limité et des plafonds de CPU, de mémoire et de temps. Donner à chaque outil et à chaque agent seulement les permissions dont son travail a besoin.

**Pourquoi c’est important.** Les agents qui écrivent du code sont utiles justement parce qu’ils exécutent du code. Ce même code peut être faux, ou piloté par une injection.

**Votre règle.** Un sandbox dès le premier jour. « Juste sur mon ordinateur pour l’instant », c’est comme ça que les secrets fuient.

## Famille 5 : la production

La différence entre une démo et un produit, c’est ce qui se passe à la centième exécution.

![La pile d’évals et pass^k, une trace avec des spans imbriqués, l’exécution durable avec checkpoints, et la boucle d’ingénierie du harness](/blog/agentic-engineering-20-concepts/production.fr.svg)

### 17. Les évals

**Ce que c’est.** Des [tests](/fr/glossary/evals) pour agents à plusieurs niveaux : les **outils** (bon appel, bons arguments), la **trajectoire** (le chemin était-il acceptable ?), le **résultat** (était-il correct ?) et **en ligne** (est-il toujours bon en production ?).

**Pourquoi c’est important.** Les agents sont non déterministes et à plusieurs étapes, donc « ça a marché quand j’ai essayé » ne veut pas dire grand-chose. Suivez **pass^k** (les k essais réussissent), une notation du benchmark τ-bench : un agent qui réussit 90 % du temps ne réussit 5 fois de suite qu’environ 59 % du temps. Vos utilisateurs vivent dans les 59 %.

**Votre règle.** Sans évals, pas de progrès. Commencez avec 20 vraies tâches, lancez chacune plusieurs fois, et transformez chaque échec en production en nouveau cas.

### 18. Les traces et l’observabilité

**Ce que c’est.** Une [trace](/fr/glossary/tracing) enregistre chaque appel au modèle et chaque appel d’outil d’une exécution, avec entrées, sorties, tokens, coût et durée, imbriqués en spans.

**Pourquoi c’est important.** Sans traces, vous déboguez une boîte noire à coups de print. Plus de détails dans [Monitoring Agents When Logs Aren’t Enough](/blog/ai-agents-05-monitoring-ai-agents) (en anglais).

**Votre règle.** Lisez cinq traces ratées et cinq réussies chaque semaine. Chaque revue doit produire un nouveau cas d’éval ou une correction d’outil.

### 19. L’exécution durable

**Ce que c’est.** Les exécutions d’agents sont des **jobs**, pas des requêtes web. Une file d’attente distribue les étapes à des workers, l’état est sauvegardé après chaque étape, et une exécution plantée reprend au lieu de tout recommencer.

**Pourquoi c’est important.** Les vraies exécutions durent des minutes, appellent des outils lents et attendent des humains. Un timeout de requête ne devrait jamais vous coûter un remboursement à moitié fait.

**Votre règle.** Mettez une clé d’idempotence sur chaque appel d’outil qui modifie quelque chose, pour qu’un nouvel essai ne paie jamais deux fois.

### 20. L’ingénierie du harness

**Ce que c’est.** Le [harness](/fr/glossary/agent-harness), c’est tout ce qui entoure le modèle : prompts, outils, gestion du contexte, mémoire, skills, garde-fous, orchestration. L’ingénierie du harness consiste à améliorer ce système avec des preuves, sans changer le modèle.

**Pourquoi c’est important.** Mettez le même modèle dans deux harness, et vous pouvez obtenir un assistant brillant et un assistant inutile (le tour complet : [The Agent Harness](/blog/ai-agents-07-agent-harness), en anglais). La recherche va plus loin : [Harness²](https://github.com/google-research/harness2) de Google Research laisse les agents proposer des modifications de leur harness, les tester sur la même tâche, et garder seulement ce que les preuves soutiennent.

**Votre règle.** Lancez les évals, lisez les traces, changez **une seule** partie du harness, relancez, puis gardez ou annulez. Un changement à la fois, sinon vous ne saurez pas ce qui a aidé.

## Les erreurs fréquentes

- **Apprendre les frameworks avant les concepts.** Les frameworks changent chaque trimestre. Ces vingt idées, non.
- **Sauter directement au multi-agent.** Commencez tout en bas et méritez chaque échelon.
- **La sécurité dans le prompt.** Faites-la respecter dans la garde d’action.
- **Livrer sans évals ni traces.** Chaque changement devient alors une supposition.

## Votre fiche récap

![Fiche récap : 20 concepts d’ingénierie agentique, cœur, contexte, coordination, sécurité, production](/blog/agentic-engineering-20-concepts/recap.fr.jpg)

### Ce que vous avez appris

- Le cœur : une boucle avec une limite d’étapes, des appels d’outils typés, des sorties validées et des skills chargés à la demande.
- Le contexte est un budget : compactez les longues exécutions, écrivez la mémoire exprès, et notez ce que vous trouvez.
- La coordination : commencez au plus bas échelon, faites du plan une donnée, et le multi-agent seulement quand ça paie.
- Le contrôle : les règles dans le code, un humain avant l’irréversible, jamais le trio complet, et un sandbox pour le code.
- La production : des évals avec pass^k, des traces que vous lisez vraiment, des exécutions durables, et un changement de harness à la fois.

### Exercice

Prenez un agent que vous avez construit ou utilisé au travail. Notez-le de 0 à 2 sur chacun des 20 concepts (0 = absent, 1 = en partie, 2 = solide). Vos trois notes les plus basses sont votre feuille de route du mois prochain.

## Pour aller plus loin

Chaque famille ici est un module de mon cours **[Design patterns agentiques : de la boucle à la production](/fr/courses/agentic-design-patterns)** : vous construisez chaque concept sur un vrai projet, d’une boucle de 12 lignes à un agent avec garde-fous, évals en CI et traces en production.

Si un terme était nouveau, le [glossaire IA](/fr/glossary) donne des définitions simples, et les [parcours](/fr/paths) montrent par où commencer.
