# Démystifier les agents IA

Notes pour une présentation visant à démystifier ce qu'est réellement un agent IA, comment ses composants s'articulent et ce qui se passe sous le capot.

---

## 1. Un LLM est un prédicteur de messages

Un LLM (Large Language Model) peut être simplifié comme une fonction :

```text
f(conversation = liste de messages) -> message suivant
```

- C'est un système capable de prédire le message le plus probable dans une conversation — c'est pourquoi son exécution s'appelle l'**inférence**.
- Le **contexte** (fenêtre de contexte) correspond à la plus grande conversation que le LLM peut traiter. Il doit pouvoir contenir l'intégralité de l'historique de la conversation ainsi que le message prédit.
- Du point de vue du LLM, tout est texte représenté sous forme de **tokens**.
  - Un token est un identifiant numérique propre au tokenizer du modèle (la transformation texte ↔ tokens est spécifique à chaque famille de modèles).
  - Un token typique représente environ 3 à 4 caractères.
- D'un point de vue technique, à chaque appel, **toute la conversation** est renvoyée au LLM.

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
- Cette boucle continue jusqu'à ce que le LLM réponde par un message final marquant la fin de son tour.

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

### Sécurité et validation

- **Les risques de sécurité commencent avec les outils.** Comme le LLM est probabiliste, il peut se tromper (mauvaise prédiction) et demander des appels d'outils susceptibles d'effacer ou d'exfiltrer des données.
- Les appels d'outils doivent être **strictement validés**, **soigneusement limités** (principe du moindre privilège), et tout shell/terminal générique doit être **isolé** (sandbox).
- **Demander une validation humaine à chaque appel d'outil n'est pas viable en pratique :** un LLM peut effectuer plus d'un appel d'outil par seconde. La validation humaine doit porter sur le **résultat final**, avant de l'appliquer définitivement.

---

## 5. Les compétences (skills)

Les **skills** sont des fichiers Markdown qu'un modèle peut charger à la demande pour obtenir des instructions détaillées ou des informations sur un sujet précis.

- Techniquement, il s'agit d'un outil permettant de charger le fichier Markdown à partir du nom de la compétence, par exemple :

```json
load_skill { "name": "project-management" }
```

- Habituellement, le modèle reçoit dans son message initial la liste des skills qu'il peut charger afin de savoir quelles ressources sont disponibles.

---

## 6. Le system prompt

Le **system prompt** est le tout premier message de la conversation, placé avant le premier message de l'utilisateur.

- Il donne au LLM un **rôle** (*persona*) et des instructions générales sur la façon d'accomplir ses tâches.
- Il contient généralement la liste des **outils** et des **skills** disponibles.
- **Compromis sur le contexte :** plus on ajoute d'instructions, d'outils et de skills, plus on consomme de contexte dès le départ, ce qui réduit d'autant la taille maximale de la conversation.

---

## 7. Qu'est-ce qu'un agent ?

Au final, un **agent IA** est la combinaison de cinq éléments :

- Un **LLM** : le cerveau
- Un **harness** : l'hôte / l'orchestrateur (« l'homme du milieu »)
- Un **jeu d'outils** : les yeux, les mains, etc.
- Des **skills** : des guides d'instructions à la demande
- Un **system prompt** : le rôle, les règles et les capacités initiales

```mermaid
flowchart LR
    SP["System Prompt (persona + règles)"] --> Agent["Agent IA"]
    LLM["LLM (le cerveau)"] --> Agent
    Harness["Harness (hôte / boucle)"] --> Agent
    Tools["Outils (yeux et mains)"] --> Agent
    Skills["Skills (guides Markdown)"] --> Agent
```

### Mesurer la performance avec des benchmarks

- Pour mesurer l'efficacité d'un agent, on utilise des **benchmarks** : l'agent reçoit une situation initiale et son résultat est évalué (généralement par un système déterministe).
- Comme il s'agit d'un système probabiliste, modifier un seul élément de la combinaison peut avoir un effet majeur — ou aucun effet.
- Il est très difficile d'anticiper l'impact d'un changement. La seule méthode fiable consiste à **relancer le benchmark** et vérifier si le résultat est meilleur et/ou plus rapide.

---

## 8. Des agents spécialisés

Il n'est pas viable de créer un agent unique doté de tous les outils et de tous les skills imaginables :

- Son **system prompt** consommerait beaucoup trop de contexte avant même le début de l'échange.
- Un trop grand nombre d'outils et de consignes finirait par désorienter le modèle.

C'est pourquoi il faut créer **différents agents spécialisés** selon les catégories de tâches (par ex. développement, revue de code, gestion de projet, etc.) :

- Chaque agent dispose d'un rôle précis.
- Il ne reçoit que les **skills** et les **outils** adaptés, ce qui évite toute confusion du modèle.

---

## 9. Fonctionnalités typiques

- **Mémoire :** un outil classique du harness permet à l'agent de « prendre des notes » qu'il pourra relire plus tard (dans la même conversation ou lors d'une autre conversation).
- **Compaction du contexte :** lorsque la conversation approche de la limite de contexte, les anciens messages sont résumés à l'aide du LLM.
  - Le **system prompt** et le **message initial de l'utilisateur** sont toujours conservés.
  - Tout n'est pas renvoyé ou gardé tel quel : les chaînes de pensée ainsi que les appels d'outils et leurs résultats sont généralement tronqués pour réduire le coût de pré-remplissage (*prefill*).

---

## 10. Qu'est-ce que le cache de tokens (KV Cache) ?

On parle en réalité du **KV Cache** (*Key-Value Cache*).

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

- Un GPU grand public met environ **~10 minutes** pour ingérer **100k tokens**, contre **moins d'une minute** pour un GPU de gamme entreprise.
- C'est pour cette raison qu'il est important de **compacter** une conversation restée inactive pendant quelques heures : si son cache a été évincé, une conversation plus courte répondra plus vite et consommera moins de calcul GPU.
