---
title: "Le paysage des LLM 04 : au-delà de l’anglais, l’arabe, les dialectes et la darija"
summary: Pourquoi l’arabe est plus difficile pour les LLM que son nombre de locuteurs ne le laisse penser, les modèles pensés pour l’arabe (Jais, Falcon-H1 Arabic, ALLaM, Fanar, Atlas-Chat), les classements qui les testent correctement, et comment construire votre propre jeu de test en dialecte.
date: 2026-10-24
time: 11:30
series: Le paysage des LLM
part: 4
tags: LLM, TAL arabe, Darija, Multilingue, Benchmarks
cover: /blog/llm-landscape-04-beyond-english/cover.fr.jpg
---

> Partie 4 du **Paysage des LLM**. La [partie 3](/fr/blog/llm-landscape-03-kinds-of-models) présentait les types de modèles. Maintenant, une question qui me tient à cœur : est-ce qu’ils parlent bien *nos* langues ?

## Une langue sur le papier, plusieurs dans la vie

L’arabe compte des centaines de millions de locuteurs. On s’attendrait à ce que les LLM le gèrent aussi bien que le français ou l’espagnol. Souvent, ce n’est pas le cas, et la raison n’est pas seulement le volume de données. C’est que « l’arabe », ce sont plusieurs façons d’écrire et de parler à la fois.

![Pourquoi l’arabe est plus dur pour les LLM : arabe standard, dialectes, arabizi et alternance codique ; plus de tokens, moins de données, benchmarks traduits ; et ce qui aide](/blog/llm-landscape-04-beyond-english/arabic.fr.svg)

- **L’arabe standard moderne (MSA).** Presse, livres, documents officiels. C’est ce que contiennent la plupart des données d’entraînement et des benchmarks.
- **Les dialectes.** Golfe, égyptien, levantin, maghrébin, et bien d’autres. C’est ce que les gens écrivent vraiment dans les messages, commentaires et chats de support. Les darijas algérienne et marocaine sont loin du standard, en vocabulaire comme en grammaire.
- **L’arabizi.** De l’arabe écrit en lettres latines, avec des chiffres pour les sons manquants :
  - 3 pour ع
  - 7 pour ح
  - 9 pour ق
- **L’alternance codique.** Une phrase, deux ou trois langues. En Algérie, un message peut mélanger darija, français et un peu d’anglais sans sourciller.

Un modèle peut être excellent en arabe standard et trébucher sur un client qui écrit « rani nestanna f la commande ta3i ».

## Ce qui coince

**1. La taxe des tokens.** Les tokenizers sont surtout entraînés sur des textes très anglophones, donc l’arabe demande souvent plus de tokens pour la même idée. Plus de tokens, c’est une facture plus élevée, des réponses plus lentes et moins de place dans la fenêtre de contexte. Refaites l’exercice de la partie 1, ou collez une phrase dans mon [compteur de tokens](/fr/tools/token-counter) : la différence saute aux yeux.

**2. Moins de données, surtout pour les dialectes.** Le web regorge d’arabe standard, beaucoup moins de darija écrite, et elle est souvent courte, informelle, avec une orthographe variable.

**3. Les benchmarks traduits.** Beaucoup de tests arabes sont traduits de l’anglais. Ils ratent la culture et les dialectes, et des erreurs de traduction s’y glissent. Quand le TII a construit son classement **QIMMA** en 2026, il a d’abord vérifié les benchmarks eux-mêmes et trouvé des problèmes même dans des jeux natifs : mauvaises réponses de référence, erreurs d’encodage, étiquettes incohérentes.

**4. Les moyennes cachent les écarts.** Un modèle peut avoir la meilleure moyenne d’un classement arabe et échouer sur du golfe, de l’égyptien ou du maghrébin. Regardez toujours le détail.

## La carte des LLM arabes

![La carte des LLM arabes : modèles pensés pour l’arabe, généralistes multilingues solides, et où les comparer](/blog/llm-landscape-04-beyond-english/map.fr.svg)

### Les modèles pensés pour l’arabe

- **Jais** (Inception, du groupe G42, avec MBZUAI, Émirats). L’un des premiers grands modèles centrés sur l’arabe, entraîné de zéro sur de l’arabe et de l’anglais. **Jais 2** figure parmi les meilleurs modèles des classements arabes récents.
- **Falcon-H1 Arabic** (TII, Abu Dhabi). Des versions adaptées à l’arabe de la famille Falcon-H1, en plusieurs tailles, publiées ouvertement.
- **ALLaM** (développé par la SDAIA, désormais géré par HUMAIN, Arabie saoudite). Entraîné sur un grand corpus arabe et anglais ; solide sur les tests de connaissances en arabe.
- **Fanar** (QCRI, Université Hamad Bin Khalifa, Qatar). Des modèles centrés sur l’arabe, dont une version multimodale.
- **Atlas-Chat** (MBZUAI). Des modèles conçus spécialement pour la **darija marocaine**, un bon exemple de travail centré sur un dialecte.

### Et la darija algérienne ?

Honnêtement : très peu de modèles la ciblent directement. Pour les tâches de classification, des modèles encodeurs comme **DziriBERT** (entraîné sur des textes algériens) sont utilisés depuis des années. Pour la génération, le mieux aujourd’hui est de tester les grands modèles multilingues et ceux qui connaissent le maghrébin sur vos propres exemples, et d’envisager le fine-tuning d’un petit modèle ouvert sur vos données.

### Les généralistes multilingues solides

N’ignorez pas les grandes familles. Les modèles **Qwen** dominent une partie du classement QIMMA, **Gemma** offre de petites options locales, et les API frontière (**Claude, GPT, Gemini**) sont fortes en arabe standard et souvent correctes en dialecte. La seule façon de savoir pour votre cas, c’est de tester.

### Où comparer

- **Open Arabic LLM Leaderboard (OALL).** Lancé par le TII sur Hugging Face. La version 2 est passée à des benchmarks arabes natifs.
- **QIMMA** (TII, 2026). Valide les benchmarks avant de noter les modèles, couvre sept domaines dont la culture, le droit, la médecine, la poésie et le code.
- **ArabicMMLU.** Des questions scolaires et d’examens de pays arabophones, écrites en arabe, pas traduites.
- **Votre propre jeu de test.** Le seul classement qui mesure *vos* utilisateurs.

## Construisez votre jeu de test en dialecte

C’est l’heure la plus utile que vous passerez ce mois-ci.

1. **Rassemblez 50 vrais messages** de vos utilisateurs ou de votre contexte : tickets de support, commentaires, transcriptions vocales. Retirez les données personnelles.
2. **Couvrez la variété :** arabe standard, votre dialecte, arabizi, et mélange darija-français.
3. **Écrivez le résultat attendu** pour chacun : la bonne catégorie, la bonne extraction ou une réponse de référence.
4. **Lancez chaque modèle candidat** sur le même jeu, plusieurs fois.
5. **Notez par variété**, pas seulement en moyenne. Notez aussi le nombre de tokens : c’est votre coût.

Ces 50 messages vous en apprendront plus que n’importe quel classement.

## Les erreurs fréquentes

- **Tester seulement en arabe standard.** Vos utilisateurs n’écrivent pas comme un journal.
- **Faire confiance à un benchmark traduit.** Préférez les benchmarks natifs, et votre propre jeu.
- **Oublier la taxe des tokens.** Comparez le coût par message, pas seulement par token.
- **Effacer le dialecte.** Convertir la darija en arabe standard avant le modèle peut perdre du sens. Testez les deux.

## Votre fiche récap

![Fiche récap : au-delà de l’anglais, arabe, dialectes, arabizi, LLM arabes, benchmarks](/blog/llm-landscape-04-beyond-english/recap.fr.jpg)

### Ce que vous avez appris

- L’arabe, c’est l’arabe standard, de nombreux dialectes, l’arabizi et l’alternance codique, souvent dans la même conversation.
- Le texte arabe coûte souvent plus de tokens, et les dialectes ont bien moins de données.
- Les benchmarks traduits ratent la culture et le dialecte ; les moyennes cachent les écarts.
- Modèles pensés pour l’arabe : Jais, Falcon-H1 Arabic, ALLaM, Fanar, et Atlas-Chat pour la darija marocaine.
- Comparez avec OALL, QIMMA, ArabicMMLU et surtout votre propre jeu de test en dialecte.

### Exercice

Construisez le jeu de 50 messages ci-dessus pour un vrai cas d’usage. Lancez deux modèles : un pensé pour l’arabe, un généraliste multilingue. Partagez les scores par dialecte avec votre équipe ; c’est le moyen le plus rapide de clore un débat « quel modèle ? ».

## Pour aller plus loin

Mon cours **[Les LLM pour l’arabe et la darija](/fr/courses/llms-for-arabic-and-darija)** traite tout ça en profondeur : tokenisation, données dialectales, évaluation, et fine-tuning d’un petit modèle ouvert pour l’arabe d’Afrique du Nord.

**Dans la suite de la série, partie 5 :** comment lire un benchmark sans se faire avoir.
