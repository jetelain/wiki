# Démystifier les agents IA

Notes pour une présentation visant à démystifier ce qu'est réellement un agent IA, comment ses composants s'articulent et ce qui se passe sous le capot.

---

## 1. Un LLM est un prédicteur de messages

Un LLM (Large Language Model) peut être simplifié comme une fonction :

```text
f(conversation = liste de messages) -> message suivant
```

- C'est un système capable de prédire le message le plus probable dans une conversation — c'est pourquoi son exécution s'appelle l'**inférence**.
- **Un LLM est sans état (*stateless*) :** il ne conserve aucune mémoire intégrée entre deux appels. À chaque appel, **toute la conversation** doit lui être renvoyée.
- **Non-déterminisme :** exécuter exactement la même conversation deux fois peut produire des chemins ou des résultats légèrement différents.
- Le **contexte** (fenêtre de contexte) correspond à la plus grande conversation que le LLM peut traiter. Il doit pouvoir contenir l'intégralité de l'historique de la conversation ainsi que le message prédit.
- Du point de vue du LLM, tout est texte représenté sous forme de **tokens**.
  - Un token est un identifiant numérique propre au tokenizer du modèle (la transformation texte ↔ tokens est spécifique à chaque famille de modèles).
  - Un token typique représente environ 3 à 4 caractères.
  - Sous le capot, le LLM prédit un **token** à la fois jusqu'à ce qu'un token d'arrêt marque la fin du message.

---

## 2. Les LLM sont entraînés avec un formatage spécial

Les LLM agentiques sont entraînés pour structurer chaque message prédit en trois parties possibles :

- Une **chaîne de pensée** (*chain of thought* / raisonnement)
- Un **message destiné à l'utilisateur**
- Un ou plusieurs **appels d'outils** (*tool calls*) formatés en JSON

Points clés :

- Tous les messages prédits sont ajoutés à la conversation.
- Tous les LLM ne peuvent pas être agentiques : le modèle doit avoir été spécifiquement entraîné pour cela.
- Chaque famille de LLM possède son propre dialecte de formatage. Le serveur d'inférence (comme **vLLM** ou **Ollama**) traduit ce dialecte vers des protocoles standards.

---

## 3. Le harness (abusivement appelé « agent »)

Le **harness** est un programme informatique classique qui appelle le LLM via un protocole standard et joue le rôle d'**hôte** de la conversation.

- Il envoie la conversation au LLM.
- Lorsque le message prédit par le LLM contient des **appels d'outils**, le harness exécute ces appels, ajoute un nouveau message contenant les résultats des outils dans la conversation, puis rappelle le LLM.
- Cette boucle continue jusqu'à ce que le LLM réponde par un message final (sans appel d'outil) marquant la fin de son tour.

```mermaid
sequenceDiagram
    participant User as "Utilisateur"
    participant Harness as "Harness (Hôte)"
    participant LLM as "LLM"
    participant Tool as "Outil"

    User->>Harness: "Demande initiale"
    loop "Tant que le LLM n'a pas fini son tour"
        Harness->>LLM: "Envoie toute la conversation"
        LLM-->>Harness: "Message prédit (raisonnement + JSON d'appel d'outil)"
        Harness->>Tool: "Exécute l'appel d'outil"
        Tool-->>Harness: "Résultat de l'outil (texte)"
        Harness->>Harness: "Ajoute le résultat à la conversation"
    end
    Harness->>LLM: "Envoie la conversation mise à jour"
    LLM-->>Harness: "Message final pour l'utilisateur"
    Harness-->>User: "Affiche la réponse"
```

---

## 4. Les outils (tools)

Les outils peuvent être **intégrés** au harness ou fournis par des applications externes via des protocoles comme **MCP (Model Context Protocol)**.

- Techniquement, un outil est tout composant qui accepte du **JSON** en entrée et renvoie du **texte** qui sera fourni en réponse au LLM.
- Exemples typiques : `file_read` (parfois `read`), `bash`, ou tout outil métier spécifique.
- **Accéder à de grandes bases de connaissances (Recherche / RAG) :** un agent ne « connaît » pas une base de code ou un wiki d'entreprise par magie — il appelle simplement des outils de recherche (`grep`, recherche de fichiers ou recherche sémantique/vectorielle) pour injecter les extraits pertinents dans la conversation.

### Sécurité et validation

- **Les risques de sécurité commencent avec les outils.** Comme le LLM est probabiliste, il peut se tromper (mauvaise prédiction) et demander des appels d'outils susceptibles d'effacer ou d'exfiltrer des données.
- **Injection de prompt (*prompt injection*) :** comme tout n'est que texte pour le LLM, des instructions malveillantes dissimulées dans un fichier, une page web ou un e-mail retourné par un outil peuvent détourner le prochain appel d'outil de l'agent.
- Les appels d'outils doivent être **strictement validés**, **soigneusement limités** (principe du moindre privilège), et tout shell/terminal générique doit être **isolé** (sandbox).
- **Demander une validation humaine à chaque appel d'outil n'est pas viable en pratique :** un LLM peut effectuer plus d'un appel d'outil par seconde. La validation humaine doit porter sur le **résultat final**, avant de l'appliquer définitivement.

---

## 5. Le system prompt

Le **system prompt** est le tout premier message de la conversation, placé avant le premier message de l'utilisateur.

- Il donne au LLM un **rôle** (*persona*) et des instructions générales sur la façon d'accomplir ses tâches.
- Il contient généralement la liste des **outils** et des **skills** disponibles.
- **Compromis sur le contexte :** plus on ajoute d'instructions, d'outils et de skills dès le départ dans le system prompt, plus on consomme de contexte avant même le début de l'échange — ce qui réduit d'autant la place restante pour la tâche réelle.

---

## 6. Les compétences (skills)

Les **skills** résolvent le problème de surcharge du system prompt en permettant de charger des instructions **à la demande** plutôt que tout inclure dès le départ.

- Les skills sont des fichiers Markdown qu'un modèle peut charger lorsqu'il en a besoin pour obtenir des instructions détaillées ou des informations de référence sur un sujet précis.
- Techniquement, un skill s'appuie sur un outil permettant de charger le fichier Markdown à partir de son nom, par exemple :

```text
load_skill { "name": "project-management" }
```

- Habituellement, le system prompt ne liste que les noms et courtes descriptions des skills disponibles afin que le modèle sache quelles ressources charger au moment opportun.

---

## 7. Qu'est-ce qu'un agent ?

Au final, un **agent IA** est la combinaison de cinq éléments :

- Un **LLM** : le cerveau
- Un **harness** : l'hôte / l'orchestrateur (« l'homme du milieu »)
- Un **jeu d'outils** : les yeux, les mains, etc.
- Un **system prompt** : le rôle, les règles et les capacités initiales
- Des **skills** : des guides d'instructions à la demande

```mermaid
flowchart LR
    SP["System Prompt (persona + règles)"] --> Agent["Agent IA"]
    LLM["LLM (le cerveau)"] --> Agent
    Harness["Harness (hôte / boucle)"] --> Agent
    Tools["Outils (yeux et mains)"] --> Agent
    Skills["Skills (guides Markdown)"] --> Agent
```

### Mesurer la performance : benchmarks et usage réel

- Pour mesurer l'efficacité d'un agent, on utilise des **benchmarks** : l'agent reçoit une situation initiale et son résultat est évalué (généralement par un système déterministe).
- Comme il s'agit d'un système probabiliste et non déterministe, modifier un seul élément de la combinaison (modèle, prompt, outil ou skill) peut avoir un effet majeur — ou aucun effet.
- Il est très difficile d'anticiper l'impact d'un changement. La seule méthode fiable consiste à **relancer le benchmark** et vérifier si le résultat est meilleur et/ou plus rapide.
- **Mesures d'usage réel :** au-delà des benchmarks, il est essentiel de mesurer l'utilisation en conditions réelles — outils et skills effectivement utilisés, taux d'erreur, temps d'exécution et nombre de tokens consommés — afin de s'assurer que le système est réellement efficace.
- **Analyse des conversations :** analyser régulièrement les transcriptions (*transcripts*) de conversations permet d'identifier des problèmes concrets (formulation ambiguë dans un skill, ergonomie d'un outil, impasses récurrentes, etc.).
- **Facteurs de friction dans les données :** les points de friction ne viennent pas uniquement de l'agent lui-même — ils peuvent aussi résider dans les données qu'il doit traiter (par ex. des fichiers sources extrêmement volumineux mêlant plusieurs langages de programmation compliquent nettement le travail de l'agent). Il existe donc aussi une marge d'amélioration importante dans les données et le code manipulés eux-mêmes.

---

## 8. Agents spécialisés et sous-agents

Il n'est pas viable de créer un agent unique doté de tous les outils et de tous les skills imaginables :

- Son **system prompt** consommerait beaucoup trop de contexte avant même le début de l'échange.
- Un trop grand nombre d'outils et de consignes finirait par désorienter le modèle.

C'est pourquoi il faut créer **différents agents spécialisés** selon les catégories de tâches (par ex. développement, revue de code, gestion de projet, etc.) :

- Chaque agent dispose d'un rôle précis.
- Il ne reçoit que les **skills** et les **outils** adaptés, ce qui évite toute confusion du modèle.

### Sous-agents (démystifier les « systèmes multi-agents »)

- Un « système multi-agent » n'est souvent qu'un agent principal qui appelle un outil lançant **une autre boucle de harness** (un **sous-agent**) doté de son propre system prompt, de ses outils spécialisés et d'une fenêtre de contexte vierge.
- Une fois sa sous-tâche terminée, le sous-agent ne renvoie qu'un résumé concis à l'agent principal — ce qui évite de polluer le contexte principal avec des étapes intermédiaires et des sorties d'outils volumineuses.

---

## 9. Fonctionnalités typiques

- **Mémoire :** un outil classique du harness permet à l'agent de « prendre des notes » qu'il pourra relire plus tard (dans la même conversation ou lors d'une autre conversation), compensant ainsi l'absence d'état du LLM.
- **Dégradation du contexte (*context rot*) :** bien avant d'atteindre la limite maximale de la fenêtre de contexte, la qualité du raisonnement diminue à mesure que les sorties d'outils volumineuses et les impasses s'accumulent.
- **Compaction du contexte :** lorsque la conversation devient trop longue ou approche de la limite de contexte, les anciens messages sont résumés à l'aide du LLM.
  - Le **system prompt** et le **message initial de l'utilisateur** sont toujours conservés.
  - Tout n'est pas renvoyé ou gardé tel quel : les chaînes de pensée ainsi que les appels d'outils et leurs résultats sont généralement tronqués pour réduire le coût de pré-remplissage (*prefill*) et garder un contexte propre.

---

## 10. Qu'est-ce que le cache de tokens (KV Cache) ?

On parle en réalité du **KV Cache** (*Key-Value Cache*) au sein du serveur d'inférence.

- Pour prédire le message suivant, le modèle devrait normalement rejouer toute la conversation token par token afin de reconstruire son état interne (KV) avant de générer la suite — ce qui serait extrêmement lent et coûteux.
- Pour éviter cela, une partie de la **mémoire GPU** est réservée à un ou plusieurs KV caches.
- Lorsqu'un appel arrive, le moteur d'inférence cherche un KV cache existant contenant le plus long préfixe commun de la conversation demandée, **n'ingère que l'écart manquant** (en général les résultats d'outils ou un nouveau message utilisateur), puis lance la prédiction/inférence.

```mermaid
flowchart LR
    Req["Conversation entrante"] --> Match["Recherche du plus long préfixe en KV Cache"]
    Match --> Gap["Ingestion du seul écart manquant (résultats d'outils / message)"]
    Gap --> Infer["Génération du message suivant (inférence)"]
```

### Impact concret

- **Les boucles d'agent coûtent bien plus cher qu'un simple chat :** une tâche en 20 étapes effectue 20 appels au LLM avec une conversation qui grandit à chaque tour (croissance quadratique des tokens en entrée sans cache), ce qui rend le KV/prompt cache essentiel pour la latence et le coût.
- **Invalidation du préfixe :** comme le cache s'aligne depuis le *début* de la conversation, modifier un élément au début (par ex. insérer une date/heure dynamique dans le system prompt, ou réécrire l'historique lors d'une compaction) casse la correspondance de préfixe et oblige à tout ré-ingérer.
- **Écart matériel :** selon la taille du modèle et le matériel, ingérer **100k tokens** peut prendre **plusieurs minutes (jusqu'à ~10 minutes)** sur un GPU grand public, contre **quelques secondes / moins d'une minute** sur un GPU de gamme entreprise.
- C'est pour cette raison qu'il est important de **compacter** une conversation restée inactive pendant quelques heures : si son cache a été évincé, une conversation plus courte répondra plus vite et consommera moins de calcul GPU.

---

## 11. Workflows vs Agents (quand ne *pas* utiliser un agent)

- Tous les problèmes d'IA ne nécessitent pas une boucle agentique autonome.
- **Workflows :** si les étapes sont fixes et prévisibles, un programme déterministe classique effectuant des appels ciblés au LLM sera **plus rapide, moins coûteux, plus sûr et plus fiable**.
- **Agents :** réservez les boucles d'agents aux tâches ouvertes dont l'enchaînement exact des étapes ne peut pas être codé à l'avance et doit s'adapter aux résultats intermédiaires des outils.

---

## Concepts avancés

### 12. La température

- Dans la section 1, nous avons indiqué qu'un LLM est non déterministe — ce n'est pas tout à fait exact.
- Un LLM peut se comporter comme une **fonction pure** et renvoyer systématiquement le même résultat lorsque la **température vaut 0** (à conditions d'exécution identiques).
- La **température** représente le facteur d'aléa introduit lors du choix des tokens dans les calculs du LLM.
- Fixer `temperature = 0` conduit le modèle à choisir systématiquement la suite la plus « probable », mais cela peut le bloquer dans un **optimum local**, parfois très éloigné de la meilleure réponse qu'il est capable de produire.
  - *Analogie :* pour atteindre le plus haut sommet d'une chaîne de montagnes, il ne faut pas s'arrêter au premier pic où l'on ne peut plus monter — il faut parfois redescendre dans la vallée pour rejoindre le véritable sommet.
- En pratique, les modèles de raisonnement et de code peuvent perdre en qualité ou boucler sur des répétitions à `temperature = 0` ; les agents utilisent donc généralement une température faible mais non nulle (ou la valeur par défaut recommandée par le modèle).

### 13. La distillation

- La **distillation** consiste à utiliser un modèle très performant (modèle *frontier*) pour générer des « conversations idéales » afin d'entraîner un modèle plus petit (à partir de zéro ou depuis un modèle de base existant).
- Démarche typique : récupérer des cas concrets (collectés sur Internet, ou issus d'un GitLab et d'une documentation internes), demander à un modèle *frontier* de résoudre le problème, retravailler et affiner les conversations (éventuellement à l'aide du modèle *frontier* lui-même), puis lancer l'entraînement.
- **Extrêmement coûteux :** nécessite énormément de données et de conversations, ainsi qu'un temps GPU considérable.
- **Attention aux licences :** la plupart des fournisseurs de modèles *frontier* interdisent cet usage dans leurs conditions d'utilisation — vérifiez toujours que cette pratique est autorisée.

### 14. Fine-tuning et entraînement par renforcement

- Le principe ressemble à la distillation, mais à une **échelle nettement plus réduite**, en ajustant les poids d'un modèle existant pour qu'il adopte plus fiablement le comportement attendu :
  - **Fine-tuning supervisé (*Supervised Fine-Tuning* / SFT) :** vous rédigez à la main (ou générez à l'aide d'un modèle suffisamment capable) un jeu de données relativement petit de « conversations idéales » adaptées à vos outils et à vos cas métier afin que le modèle apprenne à les imiter.
  - **Entraînement par renforcement (*Reinforcement Training* / RL) :** vous laissez l'agent tenter les tâches par lui-même, vous évaluez le résultat avec un vérificateur ou un benchmark déterministe (par ex. des tests unitaires), et vous renforcez les trajectoires qui ont réussi.
- **Portée réaliste :** cela ne rendra **pas** le modèle omniscient sur vos connaissances internes, mais cela l'aidera nettement à mieux utiliser vos outils et à suivre vos procédures.
- **Relativement abordable :** un petit jeu de données et quelques heures de GPU suffisent.

---

## Mémoire VRAM

### 15. Le goulot d'étranglement

- Le calcul d'inférence lors de la génération n'est pas très complexe ; le véritable goulot d'étranglement est la **bande passante mémoire**.
- La vitesse ne dépend pas seulement du nombre de tokens, mais surtout du **nombre de paramètres du modèle à activer** (c'est-à-dire à faire transiter sur le bus mémoire) pour prédire chaque token.
- **Modèles denses :** tous les paramètres sont activés pour chaque token, ils doivent donc tous passer par le bus mémoire.
  - Exemple : **Qwen3.8 27B** est un modèle dense ; ses **27 milliards** de paramètres doivent être activés à chaque token.
- **Modèles *sparse* / *Mixture-of-Experts* (MoE) :** seule une fraction des paramètres est activée par token.
  - Exemple : **DeepSeek-V4.1-Flash** compte **763 Md** de paramètres au total, mais seulement **13 Md** actifs par token.
- Ainsi, un modèle plus petit peut être **plus lent** qu'un très gros modèle MoE s'il est dense.

### 16. Le matériel

En représentation native **16 bits flottants (FP16 / BF16)**, chaque paramètre occupe **2 octets** (`A27B` = **54 Go** lus par token ; `A13B` = **26 Go** lus par token).

Plafond théorique lié à la bande passante : `max t/s ≈ Bande passante (Go/s) / (Paramètres actifs × 2 octets)` *(en pratique, on atteint ~70–85 % de ce plafond à cause de la lecture du KV cache et des surcoûts système).*

| Matériel | Mémoire | Bande passante | Max A27B (FP16) | Max A13B (FP16) |
|---|---|---:|---:|---:|
| Mémoire unifiée (128 bits) | LPDDR5X | ~150 Go/s | ~3 t/s | ~6 t/s* |
| NVIDIA RTX 4080 (16 Go) | GDDR6X | ~717 Go/s | ~13 t/s* | ~28 t/s* |
| NVIDIA RTX 5090 (32 Go) | GDDR7 | ~1 792 Go/s | ~33 t/s* | ~69 t/s* |
| NVIDIA B300 (288 Go) | HBM3E | ~8 000 Go/s | ~148 t/s | ~308 t/s* |

- Les configurations à mémoire unifiée supérieure progressent proportionnellement à leur bande passante : la **mémoire unifiée 256 bits** (ex. Ryzen AI Max+) atteint **~256 Go/s** (~5 t/s sur A27B / ~10 t/s sur A13B en FP16).
- `(*)` **Contrainte de capacité mémoire :** ces chiffres ne reflètent que la bande passante (en supposant que le modèle tienne en mémoire). En FP16, un modèle dense de 27B pèse **~54 Go** (il ne tient pas dans 16–32 Go de VRAM sans quantification), et un MoE de 763B comme DeepSeek-V4.1-Flash demande **~1,5 To** en FP16 (**~400 Go** même en 4 bits) — il ne tiendra ni en mémoire unifiée standard (généralement ≤ 256 Go) ni sur un seul GPU, imposant un serveur multi-GPU ou un cluster.

### 17. La quantification

- Les poids d'un modèle peuvent être **quantifiés** dans une représentation numérique plus compacte (moins d'octets par paramètre), ce qui réduit à la fois l'empreinte VRAM et le volume lu par token.
- **Quantification sur 8 bits (1 octet/param) :** préserve généralement la quasi-totalité des performances du modèle tout en divisant l'empreinte mémoire par 2 et en **doublant (~2×)** le nombre de tokens générés par seconde.
- **Quantification sur 4 bits (0,5 octet/param) :** réduit légèrement la qualité, mais reste souvent suffisante en pratique — elle divise la mémoire par 4 et permet un débit environ **~4×** supérieur (par ex., sur A27B, les plafonds théoriques ~3 / ~13 / ~33 / ~148 t/s passent à ~11 / ~53 / ~133 / ~590 t/s).
- **NVFP4 (NVIDIA Blackwell) :** le format flottant 4 bits accéléré matériellement sur les GPU Blackwell (RTX 50xx, B200/B300) utilise une mise à l'échelle par blocs fine, permettant à NVIDIA d'obtenir une meilleure qualité et de meilleures performances en Q4 que les autres fabricants.

Projections théoriques liées à la bande passante sur **NVIDIA B300** (288 Go HBM3E, ~8 000 Go/s) :

| Précision | Octets / param | A27B (Poids / Max t/s) | A13B · 763B (Poids / Max t/s) |
|---|---:|---|---|
| **FP16** | 2 o | ~54 Go / ~148 t/s | ~1,5 To* / ~308 t/s* |
| **Q8** | 1 o | ~27 Go / ~296 t/s | ~763 Go* / ~615 t/s* |
| **Q4** | 0,5 o | ~14 Go / ~590 t/s | ~382 Go* / ~1 230 t/s* |

- `(*)` Dépasse la capacité d'un seul B300 de 288 Go (763B demande ~6× B300 en FP16, ~3× en Q8 ou ~2× en Q4, où le parallélisme multi-GPU multiplie aussi la bande passante agrégée).
