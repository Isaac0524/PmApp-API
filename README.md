# Service d'IA Assistant PM

Un service API IA basé sur Python Flask qui s'intègre avec Laravel pour fournir une assistance intelligente en gestion de projet en utilisant Google Gemini.

## Fonctionnalités

- **Analyse de projet** : Analyse automatique des projets et génération d'activités/tâches
- **Génération alimentée par IA** : Utilise Google Gemini pour la création intelligente de structure de projet
- **Interface de chat** : Créer des projets et des tâches via des commandes dans le chat 
- **Intégration Laravel** : Intégration API transparente avec le système PM-APP Laravel existant

## Installation

1. Cloner le dépôt

3. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
4. Configurer les variables d'environnement dans `.env` :
   ```
   DATABASE_URL=mysql+pymysql://user:password@localhost:3306/laravel_db
   GEMINI_API_KEY=votre_clé_api
   FLASK_ENV=development
   ```

## Utilisation

Démarrer le serveur Flask :
```bash
python app/main.py
```

L'API sera disponible sur `http://localhost:5000`

## Points d'API

- `POST /api/projects/analyze` - Analyser un projet et générer des activités
- `POST /api/chat` - Envoyer un message de chat pour créer/lister des projets

## Architecture

- **app/main.py** : Point d'entrée de l'application Flask
- **app/api/** : Routes et contrôleurs de l'API
- **app/core/** : Configuration et clients principaux (base de données, LLM)
- **app/models/** : Modèles de base de données
- **app/services/** : Logique métier et services


## Licence

Ce projet est sous licence .
