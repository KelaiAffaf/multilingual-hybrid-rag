---
title: "IA, médecine et cerveau 04 : risques, biais et régulation de l’IA médicale"
summary: Données biaisées, mauvais indicateurs, changement de données, hallucinations et biais d’automatisation. Deux cas réels, cinq garde-fous, et ce qu’attendent la FDA, l’AI Act européen et l’OMS.
date: 2026-10-25
time: 13:00
series: IA, médecine et cerveau
part: 4
tags: IA médicale, Biais, Régulation, AI Act, Sécurité
cover: /blog/ai-medicine-brain-04-risks-and-regulation/cover.fr.jpg
---

> Partie 4 de **IA, médecine et cerveau**. La [partie 3](/fr/blog/ai-medicine-brain-03-ai-in-medicine-today) montrait où l’IA médicale fonctionne. Voyons comment elle échoue, et les règles qui l’encadrent.
>
> Cet article est une ressource pédagogique pour les développeurs. Ce n’est ni un avis médical ni un avis juridique.

## La plupart des échecs ne viennent pas du modèle

Quand une IA médicale échoue, la cause est rarement un bug dans le réseau. C’est le plus souvent les **données** d’apprentissage, la **cible** qu’on lui a demandé de prédire, ou la **façon dont on l’utilise**.

![Cinq risques, cinq garde-fous et trois cadres de régulation pour l’IA médicale](/blog/ai-medicine-brain-04-risks-and-regulation/risks.fr.svg)

## Cinq risques

**1. Des données biaisées.** Si certains groupes manquent ou sont rares dans les données d’entraînement, le modèle fonctionne moins bien pour eux. Les jeux d’images de lésions de la peau avec peu de peaux foncées en sont un exemple connu.

**2. Le mauvais indicateur.** En 2019, Obermeyer et ses collègues publient dans *Science* une étude sur un algorithme utilisé dans des hôpitaux américains pour décider quels patients reçoivent un suivi renforcé. Il prédisait les **coûts de santé** à la place des **besoins de santé**. Comme on avait historiquement dépensé moins pour les patients noirs à niveau de maladie égal, l’algorithme les jugeait en meilleure santé qu’ils ne l’étaient. Les auteurs estiment que corriger la cible ferait passer la part de patients noirs orientés vers un suivi renforcé de 17,7 % à 46,5 %. Le modèle prédisait bien sa cible. C’est la cible qui était fausse.

**3. Le [changement de données](/fr/glossary/data-shift).** Un modèle entraîné dans un hôpital rencontre ailleurs d’autres appareils, d’autres populations, d’autres habitudes. En 2021, une validation externe d’un modèle de prédiction du sepsis très utilisé, publiée dans *JAMA Internal Medicine*, a trouvé une performance bien inférieure à celle annoncée par l’éditeur : il manquait environ deux tiers des cas de sepsis tout en déclenchant de nombreuses alertes. La pandémie a aussi bouleversé les données des patients du jour au lendemain.

**4. L’hallucination.** Les LLM écrivent un texte fluide et sûr de lui. Dans un résumé clinique, une [hallucination](/fr/glossary/hallucination) ressemble exactement à un fait : une dose, une allergie, un examen qui n’a jamais eu lieu.

**5. Le [biais d’automatisation](/fr/glossary/automation-bias).** On fait confiance à la réponse de la machine et on cesse de vérifier, même quand son propre jugement était le bon. Un bon modèle dans un circuit mal pensé peut nuire.

## Cinq garde-fous

1. **Évaluer par sous-groupe.** Rapporter la performance par âge, sexe, origine, site et appareil, jamais seulement la moyenne. Une moyenne peut cacher qui en souffre.
2. **Valider en externe.** Tester sur les données d’un autre hôpital et d’une autre période avant de croire un chiffre. C’est la [validation externe](/fr/glossary/external-validation).
3. **Garder un humain aux commandes.** Concevoir le circuit pour qu’un soignant décide, et rendre facile le désaccord avec le modèle.
4. **Surveiller après lancement.** Suivre la performance et le taux d’alertes dans le temps. Le changement de données n’arrive pas qu’une fois.
5. **Protéger la vie privée dès la conception.** Utiliser le minimum de données. Les [désidentifier](/fr/glossary/de-identification). Préférer les [données synthétiques](/fr/glossary/synthetic-data) pour le développement et les démos.

Ces garde-fous correspondent directement aux [évals](/fr/glossary/evals) et aux [garde-fous techniques](/fr/glossary/guardrails), la même discipline que j’enseigne dans [Evals for LLM Apps](/fr/courses/evals-for-llm-apps).

## Les règles

La régulation diffère selon les pays, et elle évolue. Voici la vue d’ensemble à octobre 2026. Vérifiez toujours le texte officiel en vigueur pour votre cas.

**États-Unis : la FDA.** Un logiciel qui diagnostique ou traite peut être un dispositif médical (« software as a medical device »). La FDA publie la liste des dispositifs intégrant de l’IA qu’elle a autorisés, plus de **1 600** en 2026. Elle a aussi publié des recommandations sur la façon dont les fabricants peuvent planifier à l’avance les mises à jour de leurs modèles.

**Union européenne : l’AI Act et les règles des dispositifs médicaux.** Une IA intégrée à un dispositif médical réglementé est **à haut risque** au sens de l’AI Act. Les systèmes à haut risque exigent gestion des risques, gouvernance des données, documentation, supervision humaine, et des tests de précision et de robustesse. En 2026, l’UE a adopté un amendement « Omnibus numérique » qui a décalé les dates : les obligations pour les systèmes à haut risque de l’annexe III s’appliquent à partir du **2 décembre 2027**, et pour l’IA dans des produits comme les dispositifs médicaux à partir du **2 août 2028**. Les dispositifs médicaux restent aussi soumis au règlement relatif aux dispositifs médicaux (MDR). Les données de santé sont une catégorie particulière au sens du RGPD.

**Au niveau mondial : l’OMS.** L’Organisation mondiale de la santé a publié en 2021 des recommandations sur l’éthique et la gouvernance de l’IA en santé, puis en 2024 des recommandations spécifiques aux grands modèles multimodaux (dont les LLM). Elle demande transparence, responsabilité, supervision humaine et attention à l’équité.

**Ailleurs.** De nombreux pays, en Afrique et au Moyen-Orient notamment, préparent leurs propres règles sur l’IA et les données de santé, souvent à partir des textes de l’OMS et de l’UE. Si vous développez pour un pays précis, lisez d’abord sa loi sur les données de santé.

## La checklist du développeur

- [ ] La cible est-elle le vrai résultat, ou un indicateur indirect ?
- [ ] Est-ce que je rapporte les résultats par sous-groupe ?
- [ ] Ai-je testé sur les données d’un autre site et d’une autre période ?
- [ ] Qui décide, et comment peut-il contredire le modèle ?
- [ ] Que vais-je surveiller après le lancement ?
- [ ] Est-ce que j’utilise le minimum de données, désidentifiées ou synthétiques ?
- [ ] Quelle régulation s’applique, et à partir de quand ?

### Ce que vous avez appris

- La plupart des échecs de l’IA médicale viennent des données, des cibles et des circuits d’usage.
- L’étude Obermeyer montre comment un mauvais indicateur crée un biais.
- Le changement de données et le biais d’automatisation peuvent casser un modèle prometteur sur le papier.
- Garde-fous : évals par sous-groupe, validation externe, supervision humaine, surveillance, vie privée.
- La FDA, l’AI Act européen (haut risque, nouvelles dates en 2027 et 2028) et l’OMS posent le cadre.

### Exercice

Reprenez le cas Obermeyer. Trouvez un autre indicateur indirect qui pourrait tromper un modèle en santé (par exemple le nombre de consultations comme indicateur de maladie). Qui cet indicateur désavantagerait-il ?

## Dans la suite de la série

**Partie 5 : [le labo des notes cliniques](/fr/blog/ai-medicine-brain-05-clinical-notes-lab).** Nous construisons un petit pipeline sûr qui extrait les médicaments de notes synthétiques et mesure ses propres erreurs.
