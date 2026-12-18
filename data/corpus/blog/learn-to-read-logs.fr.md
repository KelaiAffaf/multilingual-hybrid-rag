---
title: "Les logs parlent. Apprenez à les lire."
summary: La réponse est souvent déjà dans vos logs. Voici comment la trouver.
date: 2026-10-29
time: 17:00
tags: Debugging, Logs, VS Code, Observabilité, Agents IA, Python
cover: /blog/learn-to-read-logs/cover.fr.jpg
---

## L’écran rouge

Vous connaissez la scène. Le café refroidit, le terminal défile, des centaines de lignes rouges. Le réflexe : descendre tout en bas, copier la dernière erreur, la coller dans un chatbot, et espérer.

Parfois ça marche. Souvent non, parce que **la dernière ligne est rarement la cause**. C’est la fin de l’histoire, pas son début.

Car les logs racontent une histoire, dans l’ordre, avec l’heure, le lieu et les personnages. Comme un bon roman policier, l’indice est là depuis la page 3. Il suffit d’apprendre à lire.

## Anatomie d’une ligne de log

Prenons une vraie ligne, vue en construisant ce site :

```text
2026-10-26T10:22:42Z ERROR [TypeOrmModule] req=7f3a Unable to connect to the database port=5433
```

![Anatomie d’une ligne de log en six parties, et les cinq niveaux de DEBUG à FATAL](/blog/learn-to-read-logs/anatomy.fr.svg)

Six parties, six questions :

1. **Horodatage** : *quand ?* Toujours en UTC, sinon vous comparerez des heures de fuseaux différents.
2. **Niveau** : *c’est grave ?*
3. **Source** : *quel composant ?* Ici, le module qui parle à la base de données.
4. **ID de requête** : *quelle requête ?* Le fil qui relie toutes les lignes d’une même action.
5. **Message** : *que s’est-il passé ?*
6. **Contexte** : *avec quelles valeurs ?* Ici, le port 5433.

Une ligne sans horodatage, sans ID ou sans contexte, c’est un témoin qui dit « il s’est passé un truc ». Pas très utile au tribunal.

## Les niveaux : qui crie, qui chuchote

| Niveau | Sens | Que faire |
|---|---|---|
| DEBUG | Détails pour développeurs | Activer seulement pour enquêter |
| INFO | Événements normaux | Lire pour comprendre le déroulé |
| WARN | Bizarre, mais ça marche encore | Surveiller, souvent un signe avant-coureur |
| ERROR | Une opération a échoué | Enquêter |
| FATAL | L’application s’arrête | Enquêter tout de suite |

Les **WARN** méritent plus d’attention qu’on ne leur en donne. Un « retrying » ou un « slow query » répété une heure avant une panne, c’est souvent la page 3 du roman.

## La méthode en 6 étapes

![Méthode en six étapes pour lire des logs, et une vraie cascade d’erreurs partant d’une seule cause](/blog/learn-to-read-logs/method.fr.svg)

**1. Le symptôme.** Écrivez en une phrase ce qui ne va pas, quand, et pour qui. « Le site renvoie 502 depuis 10 h 22 pour tout le monde. » Cette phrase guide la recherche.

**2. Réduire.** Un service, une fenêtre de temps. Pas tous les logs de la semaine.

```bash
grep -n "2026-10-26T10:2" app.log | less
```

**3. Trouver la première erreur, pas la dernière.** C’est l’étape qui change tout. Une seule cause produit souvent une cascade. Dans notre vraie histoire :

```text
10:22:30 ERROR [TypeOrmModule] connect ECONNREFUSED 127.0.0.1:5433
10:22:33 ERROR [TypeOrmModule] Unable to connect to the database. Retrying (1)...
...
10:22:54 ERROR [TypeOrmModule] Unable to connect to the database. Retrying (9)...
10:22:54 ERROR [ExceptionHandler] connect ECONNREFUSED 127.0.0.1:5433
```

La dernière ligne dit « l’appli a abandonné ». La première dit pourquoi : **personne n’écoute sur le port 5433**. La base de données était arrêtée. Pour la trouver vite :

```bash
grep -n -m 1 "ERROR" app.log      # la première erreur et son numéro de ligne
grep -n -B 5 -A 5 "ECONNREFUSED" app.log   # avec 5 lignes avant et après
```

**4. Suivre l’ID.** Une requête traverse souvent plusieurs services : le front, l’API, la base, un LLM. Avec un ID de requête, une seule recherche montre tout son parcours.

```bash
grep "req=7f3a" api.log worker.log
```

**5. Lire la stack trace.** Voir plus bas.

**6. Prouver.** Formulez une hypothèse (« la base est arrêtée »), testez-la (`pg_isready`), corrigez, puis vérifiez que l’erreur ne revient pas. Un correctif sans preuve, c’est une supposition.

## Lire une stack trace sans paniquer

Une stack trace, c’est la pile d’appels au moment de l’erreur. Exemple dans une petite application RAG en Python :

```text
Traceback (most recent call last):
  File "/app/main.py", line 42, in answer
    context = build_context(docs)
  File "/app/rag.py", line 18, in build_context
    return "\n".join(d["text"] for d in docs)
KeyError: 'text'
```

Trois règles :

- **En Python, lisez d’abord la dernière ligne.** C’est le type d’erreur et sa valeur : la clé `'text'` n’existe pas.
- **Puis remontez jusqu’à votre code.** Le premier fichier qui vous appartient, en partant du bas : `rag.py`, ligne 18.
- **Ignorez les bibliothèques**, sauf si votre code n’apparaît nulle part.

Ici, les documents renvoyés par la base vectorielle avaient une clé `content`, pas `text`. Deux minutes, pas deux heures.

En JavaScript et en Java, c’est l’inverse : l’erreur est **en haut**, suivie des appels du plus récent au plus ancien.

```text
TypeError: Cannot read properties of undefined (reading 'map')
    at renderList (/app/src/list.js:12:23)
    at handler (/app/src/routes.js:40:10)
    at Layer.handle (/app/node_modules/express/lib/router/layer.js:95:5)
```

Lisez la première ligne, puis le premier fichier hors de `node_modules` : `list.js`, ligne 12. Quelque chose qui devait être une liste est `undefined`.

## Quand les logs ne suffisent plus : le mode debug de VS Code

Les logs racontent ce qui s’est passé. Le **débogueur** vous permet de mettre le programme sur pause, juste avant l’accident, et de regarder à l’intérieur. Reprenons l’erreur JavaScript, dans un petit script `report.js` qui affiche des commandes à partir d’un fichier `orders.json`.

### 1. Lire le crash dans le terminal

![Terminal de VS Code : le script plante avec TypeError, et la stack trace pointe vers report.js ligne 9](/blog/learn-to-read-logs/vscode-1-crash.jpg)

1. **Le message** : on lit `.map` sur quelque chose qui vaut `undefined`.
2. **Le premier appel dans notre code** : `report.js`, ligne 9, colonne 21. Les lignes suivantes appartiennent à Node.js, on les ignore.

On sait *où*. Il reste à savoir *pourquoi*.

### 2. Poser un point d’arrêt et lancer le débogueur

![VS Code : un point d’arrêt rouge sur la ligne 9 et le bouton Start Debugging dans la vue Run and Debug](/blog/learn-to-read-logs/vscode-2-breakpoint.jpg)

1. **Point d’arrêt** : cliquez à gauche du numéro de ligne 9 (ou placez le curseur sur la ligne et appuyez sur `F9`). Un point rouge apparaît.
2. **Lancer** : ouvrez la vue *Run and Debug* (`Ctrl+Shift+D`, `Cmd+Shift+D` sur Mac), choisissez la configuration, puis cliquez sur ▷ ou appuyez sur `F5`.

La configuration vit dans `.vscode/launch.json` :

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "type": "node",
      "request": "launch",
      "name": "Debug report.js",
      "program": "${workspaceFolder}/report.js",
      "cwd": "${workspaceFolder}"
    }
  ]
}
```

### 3. Le programme est en pause : regardez à l’intérieur

![VS Code en pause sur la ligne 9 : barre de débogage, ligne surlignée, variable data dans le panneau Variables et pile d’appels](/blog/learn-to-read-logs/vscode-3-paused.jpg)

1. **La barre de débogage** : continuer (`F5`), pas à pas principal (`F10`), entrer dans la fonction (`F11`), sortir (`Shift+F11`), redémarrer, arrêter.
2. **La ligne surlignée** : la prochaine ligne à exécuter. Le crash n’a pas encore eu lieu.
3. **Variables** : `data` contient `page` et `results`. Il n’y a **pas de clé `items`**. Voilà la cause.
4. **Pile d’appels** : qui a appelé `renderList`, et depuis quelle ligne. C’est la stack trace, mais vivante.

### 4. Vérifier une hypothèse dans la console de débogage

![Console de débogage : Object.keys(data) renvoie page et results, et data.items vaut undefined](/blog/learn-to-read-logs/vscode-4-console.jpg)

Dans l’onglet *Debug Console*, tapez des expressions JavaScript pendant que le programme est en pause :

1. `Object.keys(data)` renvoie `['page', 'results']`.
2. `data.items` vaut `undefined`.

Hypothèse prouvée : l’API renvoie `results`, le code lit `items`. Correctif : `data.results.map(...)`. Étape 6 de la méthode, validée.

### Trois réglages qui font gagner du temps

- **Uncaught Exceptions** : cochez cette case dans le panneau *Breakpoints*. Le débogueur s’arrête exactement là où l’erreur est levée, sans deviner où poser le point d’arrêt.
- **Point d’arrêt conditionnel** : clic droit sur la marge, *Add Conditional Breakpoint*, puis par exemple `o.total > 5000`. La pause n’a lieu que dans le cas qui vous intéresse.
- **Logpoint** : clic droit sur la marge, *Add Logpoint*. Il écrit un message dans la console sans modifier le code. Un `console.log` qui ne finira jamais dans un commit.

### Et en Python ?

Même principe, mêmes panneaux. Installez les extensions **Python** et **Python Debugger** de Microsoft, puis utilisez cette configuration :

```json
{
  "name": "Python : fichier courant",
  "type": "debugpy",
  "request": "launch",
  "program": "${file}",
  "console": "integratedTerminal"
}
```

Sur l’exemple `KeyError: 'text'`, un point d’arrêt sur `rag.py` ligne 18 montre dans *Variables* que chaque document a une clé `content`, pas `text`.

## Les signatures à reconnaître en un coup d’œil

Certains messages reviennent si souvent qu’ils valent un indice à eux seuls.

| Message | Cause probable | Premier réflexe |
|---|---|---|
| `ECONNREFUSED` | Le service visé ne tourne pas, ou mauvais port | Vérifier qu’il est démarré et le port |
| `ETIMEDOUT`, `timeout` | Service lent, réseau, pare-feu | Mesurer la latence, vérifier le réseau |
| `429 Too Many Requests` | Limite de débit dépassée (API d’un LLM, par exemple) | Ralentir, réessayer avec un délai croissant |
| `401` / `403` | Clé absente, expirée ou sans les droits | Vérifier la variable d’environnement de la clé |
| `OOMKilled`, code de sortie `137` | Mémoire épuisée | Réduire la taille des lots, augmenter la mémoire |
| `KeyError`, `NoneType has no attribute` | Donnée absente ou forme inattendue | Afficher la donnée juste avant la ligne fautive |
| `context_length_exceeded` | Prompt trop long pour le modèle | [Compter les tokens](/fr/tools/token-counter), résumer ou découper |
| Erreur CORS dans le navigateur | Le serveur n’autorise pas l’origine | Vérifier la configuration CORS côté API |

## Des logs lisibles par une machine

Les logs en texte libre se lisent bien à l’œil, mal à grande échelle. Les **logs structurés** (une ligne JSON par événement) se filtrent en une commande. En Python, sans bibliothèque :

```python
import json, logging, sys, time, uuid

class JsonFormatter(logging.Formatter):
    converter = time.gmtime  # horodatage en UTC

    def format(self, record):
        entry = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%SZ"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        entry.update(getattr(record, "ctx", {}))
        return json.dumps(entry, ensure_ascii=False)

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
log = logging.getLogger("rag")
log.addHandler(handler)
log.setLevel(logging.INFO)

req = uuid.uuid4().hex[:8]
log.info("search done", extra={"ctx": {"req": req, "docs": 5, "ms": 132}})
log.error("llm call failed", extra={"ctx": {"req": req, "status": 429}})
```

Résultat :

```json
{"ts": "2026-10-29T16:00:49Z", "level": "ERROR", "logger": "rag", "msg": "llm call failed", "req": "a6a1284e", "status": 429}
```

Et pour filtrer avec `jq` :

```bash
jq -c 'select(.level == "ERROR")' app.log        # toutes les erreurs
jq -c 'select(.req == "a6a1284e")' app.log       # une requête de bout en bout
jq -c 'select(.ms > 100) | {msg, ms}' app.log    # ce qui est lent, champs choisis
```

Dans le terminal, sur les logs produits par le script :

![Terminal : grep trouve la première erreur avec son numéro de ligne, puis jq filtre les erreurs et les opérations lentes](/blog/learn-to-read-logs/terminal-grep-jq.jpg)

1. `grep -n -m 1 ERROR` : la première erreur, à la ligne 2.
2. `jq` : seulement les erreurs, avec tous leurs champs.
3. `jq` : seulement ce qui dépasse 100 ms, avec juste le message et la durée.

## Lire la trace d’un agent IA

Un agent IA, c’est une suite d’étapes : appels au LLM, appels d’outils, résultats. Chaque étape est un log, et l’ensemble forme une **[trace](/fr/glossary/tracing)**.

![La trace d’un agent IA étape par étape, et les cinq points à vérifier](/blog/learn-to-read-logs/agent-trace.fr.svg)

Voici une trace simplifiée d’un agent de support qui ne répond jamais :

```json
{"trace":"a91","step":1,"type":"llm","in_tokens":1840,"out_tokens":62,"ms":910,"tool_call":{"name":"search_orders","args":{"customer_id":null}}}
{"trace":"a91","step":2,"type":"tool","name":"search_orders","ms":45,"result":{"error":"customer_id is required"}}
{"trace":"a91","step":3,"type":"llm","in_tokens":1960,"out_tokens":58,"ms":870,"tool_call":{"name":"search_orders","args":{"customer_id":null}}}
{"trace":"a91","step":4,"type":"tool","name":"search_orders","ms":41,"result":{"error":"customer_id is required"}}
{"trace":"a91","step":9,"type":"llm","in_tokens":2410,"out_tokens":1024,"ms":9800,"finish_reason":"length"}
```

Ce qu’on lit :

1. **Arguments :** le modèle appelle l’outil avec `customer_id: null`. Il n’a pas l’information.
2. **Erreurs d’outil :** l’outil répond avec une erreur *dans* son résultat. Aucun code HTTP rouge, donc rien ne « plante ».
3. **Boucles :** le même appel revient, encore et encore.
4. **finish_reason :** `length` signifie que la réponse a été **coupée** à la limite de tokens.
5. **Tokens et latence :** les tokens d’entrée grossissent à chaque tour, la dernière étape prend presque 10 secondes.

Les correctifs : passer l’ID client dans le contexte, valider les arguments avant d’appeler l’outil, limiter le nombre d’itérations, et faire remonter les erreurs d’outil dans vos alertes. C’est exactement ce qu’on mesure avec des [évals](/fr/glossary/evals), au cœur de la formation [Evals for LLM Apps](/fr/courses/evals-for-llm-apps).

## Cinq erreurs à éviter

1. **Lire seulement la dernière ligne.** Remontez jusqu’à la première erreur.
2. **Écrire des secrets ou des données personnelles dans les logs.** Clés d’API, mots de passe, tokens, e-mails, numéros de patients : masquez-les à la source.
3. **Coller des logs bruts dans un chatbot.** Retirez d’abord clés, tokens et données personnelles. Un log est souvent plus bavard qu’on ne croit.
4. **Logger « Error occurred » sans contexte.** Ajoutez l’ID de requête et les valeurs utiles.
5. **Laisser DEBUG partout en production.** Le bruit cache le signal, et le stockage coûte.

### Ce que vous avez appris

- Une ligne de log répond à six questions : quand, gravité, où, quelle requête, quoi, avec quelles valeurs.
- La cause est souvent la **première** erreur, pas la dernière.
- Un ID de requête relie toutes les lignes d’une même action.
- En Python, lisez la stack trace de bas en haut ; en JavaScript et en Java, de haut en bas.
- Le débogueur de VS Code met le programme en pause : points d’arrêt, variables, pile d’appels et console pour tester une hypothèse.
- Les logs structurés en JSON se filtrent en une commande.
- Une trace d’agent se lit étape par étape : arguments, erreurs d’outil, boucles, finish_reason, tokens.

### Exercice

Prenez les logs de votre dernier projet, ou lancez le script Python ci-dessus. Trouvez la première erreur avec `grep -n -m 1`, puis suivez son ID de requête. Écrivez en une phrase le symptôme et la cause. Si vous n’y arrivez pas, c’est vos logs qu’il faut améliorer : ajoutez un ID de requête et du contexte, puis recommencez.

Bonne enquête, et gardez le café chaud.
