---
title: "IA, médecine et cerveau 01 : comment le cerveau a inspiré les réseaux de neurones, et où l’analogie s’arrête"
summary: Du neurone formel de 1943 au deep learning. Ce que les neurones artificiels ont emprunté à la biologie, ce qu’ils n’ont jamais copié, et pourquoi cet écart compte quand vous lisez des titres sur les « cerveaux artificiels ».
date: 2026-10-25
time: 10:00
series: IA, médecine et cerveau
part: 1
tags: Neurosciences, Réseaux de neurones, Deep learning, Histoire
cover: /blog/ai-medicine-brain-01-brain-inspired-networks/cover.fr.jpg
---

> **IA, médecine et cerveau** est une série en six parties : comment le cerveau a inspiré l’IA, la mémoire et l’attention, ce qui marche en IA médicale aujourd’hui, risques et règles, un labo pratique sur les notes cliniques, et comment votre propre cerveau apprend le mieux. Commencez ici.

## Pourquoi un développeur devrait s’intéresser aux neurones

Vous utilisez des « réseaux de neurones » tous les jours. Le nom suggère une copie du cerveau. Ce n’en est pas une. C’est une inspiration lointaine devenue un domaine d’ingénierie à part entière.

Savoir où s’arrête l’inspiration vous aide de deux façons :

- Vous lisez des phrases comme « ce modèle pense comme un humain » avec le bon niveau de doute.
- Vous voyez où l’IA actuelle est faible (énergie, apprentissage continu) et où va la recherche.

## Un neurone biologique en quatre parties

![Un neurone biologique à côté d’un neurone artificiel, et quatre points où l’analogie s’arrête](/blog/ai-medicine-brain-01-brain-inspired-networks/neurons.fr.svg)

- **Les dendrites** reçoivent les signaux des autres neurones.
- **Le corps cellulaire** additionne ces signaux.
- **L’axone** envoie une impulsion électrique quand le total dépasse un seuil.
- **Les synapses** relient les neurones. Certains liens sont forts, d’autres faibles, et leur force change avec l’expérience.

Votre cerveau compte environ **86 milliards de neurones** et fonctionne avec environ **20 watts**, la puissance d’une petite ampoule.

## Le neurone artificiel : de l’arithmétique, pas de la biologie

En 1943, Warren McCulloch et Walter Pitts proposent un neurone formel : il reçoit des entrées, les additionne, et renvoie 1 si la somme dépasse un seuil. En 1958, Frank Rosenblatt construit le **perceptron**, une version qui apprend ses propres poids à partir d’exemples.

Un [neurone artificiel](/fr/glossary/artificial-neuron) moderne suit toujours cette recette :

1. Multiplier chaque entrée par un **poids**.
2. Tout additionner, plus un **biais**.
3. Passer le résultat dans une **fonction d’activation**, comme ReLU.

```python
import numpy as np

def neuron(x, w, b):
    z = np.dot(w, x) + b      # somme pondérée
    return max(0.0, z)        # activation ReLU

print(neuron(np.array([0.5, 1.0]), np.array([0.8, -0.2]), 0.1))  # 0.3
```

Empilez des milliers de ces neurones en couches et vous obtenez un réseau de neurones. Empilez-en des milliards, entraînez-les sur du texte, et vous obtenez un [LLM](/fr/glossary/llm).

## Les idées qui viennent vraiment du cerveau

Certaines idées sont bien passées des neurosciences à l’IA, et elles ont marché.

- **Apprendre en changeant les connexions.** En 1949, Donald Hebb propose qu’un lien entre deux neurones se renforce quand ils sont actifs ensemble. On résume souvent l’[apprentissage hebbien](/fr/glossary/hebbian-learning) par « les cellules qui s’activent ensemble se connectent ensemble ». Les réseaux de neurones apprennent aussi en changeant la force des connexions, même si la règle est différente.
- **Des couches de motifs simples.** À la fin des années 1950 et dans les années 1960, David Hubel et Torsten Wiesel découvrent dans le cortex visuel des cellules qui réagissent aux contours, et d’autres qui les combinent. Ils reçoivent le prix Nobel en 1981. Le Neocognitron de Kunihiko Fukushima (1980) reprend cette idée en couches, qui mène aux réseaux convolutifs (CNN) qu’on utilise encore en imagerie médicale.
- **L’attention.** Le cerveau se concentre sur quelques signaux et ignore le reste. Les transformers utilisent un mécanisme du même nom. La partie 2 montre à quel point les deux diffèrent.

## Où l’analogie s’arrête

Voici quatre grands écarts.

**1. Impulsions et timing.** Les vrais neurones envoient de courtes impulsions électriques, et le *moment* où elles arrivent compte. La plupart des réseaux artificiels transmettent des nombres continus d’un seul coup, sans notion de temps. Les réseaux de neurones à impulsions et les puces neuromorphiques tentent de combler cet écart, mais cela reste un sujet de recherche.

**2. L’énergie.** Votre cerveau apprend et réfléchit avec environ 20 watts. Entraîner un modèle de pointe mobilise de grands centres de données pendant des semaines. Le cerveau est bien plus efficace par opération, et personne ne sait encore vraiment pourquoi.

**3. La rétropropagation.** Les réseaux apprennent par rétropropagation (popularisée en 1986 par Rumelhart, Hinton et Williams) : l’erreur en sortie remonte à travers toutes les couches pour ajuster chaque poids. La plupart des neuroscientifiques pensent que le cerveau ne peut pas faire exactement cela. Les vraies synapses apprennent surtout à partir de signaux locaux. Comment le cerveau attribue le mérite à travers de nombreuses couches reste une question ouverte.

**4. L’apprentissage continu.** Vous apprenez un nouveau mot aujourd’hui et vous gardez les anciens. Un réseau entraîné sur une nouvelle tâche perd souvent l’ancienne. C’est l’[oubli catastrophique](/fr/glossary/catastrophic-forgetting), décrit pour la première fois par McCloskey et Cohen en 1989. C’est l’une des raisons pour lesquelles on entraîne les modèles en grands lots avant de les figer.

## Ce que cela change pour vous

- **Lisez les promesses de « cerveau artificiel » avec prudence.** Un réseau emprunte quelques idées au cerveau. Il ne reproduit pas son fonctionnement.
- **Les neurosciences nourrissent toujours l’IA.** Le rejeu, l’attention et les systèmes de mémoire ont inspiré de vraies techniques. La partie 2 parle de mémoire.
- **L’IA nourrit aussi les neurosciences.** Des chercheurs comparent l’activité des réseaux à des enregistrements du cerveau pour tester des théories sur la vision et le langage. Les échanges vont dans les deux sens.

### Ce que vous avez appris

- Un neurone biologique additionne ses entrées et envoie une impulsion. Un neurone artificiel calcule une somme pondérée et une activation.
- Le perceptron (1958) a été le premier neurone artificiel à apprendre ses propres poids.
- L’idée de Hebb et le cortex visuel en couches ont inspiré les règles d’apprentissage et les CNN.
- Le cerveau utilise des impulsions, consomme environ 20 watts, n’utilise probablement pas la rétropropagation et apprend sans oublier.

### Exercice

Écrivez la fonction `neuron` ci-dessus, puis ajoutez un second neurone et une seconde couche. Changez un poids et observez la sortie. Vous venez de construire le plus petit réseau de neurones possible.

## Dans la suite de la série

**Partie 2 : [attention et mémoire](/fr/blog/ai-medicine-brain-02-attention-and-memory).** Mémoire de travail, hippocampe et fenêtre de contexte : mêmes mots, machines différentes.
