import google.generativeai as genai
from .config import Config
import logging
import json
from typing import Dict, List, Optional
import re

logger = logging.getLogger(__name__)

class GeminiClient:
    """Google Gemini AI client for intelligent project management"""
    
    def __init__(self):
        self.config = Config()
        self.model = None
        self._setup_gemini()
    
    def _setup_gemini(self):
        """Setup Google Gemini API"""
        try:
            genai.configure(api_key=self.config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            logger.info("Google Gemini API configured successfully")
        except Exception as e:
            logger.error(f"Failed to configure Gemini API: {e}")
            raise
    
    def _clean_json_response(self, text: str) -> str:
        """Clean and extract JSON from Gemini response"""
        text = text.strip()
        
        # Remove markdown code blocks
        if text.startswith('```json'):
            text = text[7:]
        elif text.startswith('```'):
            text = text[3:]
        if text.endswith('```'):
            text = text[:-3]
        
        # Find JSON object in text
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            text = json_match.group()
        
        return text.strip()
    
    def analyze_project(self, project_title: str, project_description: str) -> Dict:
        """Analyze project and generate activities/tasks using Gemini's intelligence"""
        
        prompt = f"""
        Tu es Gemini, l'IA avancée de Google avec une expertise approfondie en gestion de projet. 
        Ton objectif est de générer une planification réaliste et personnalisée, adaptée au projet présenté. 

        PROJET À ANALYSER :
        Titre: {project_title}
        Description: {project_description or "Pas de description fournie"}

        DIRECTIVES IMPORTANTES :
        - Ne propose pas un plan générique basé uniquement sur les 5 phases classiques (initiation, conception, exécution, etc.)
        - Identifie le **secteur d’activité** et le **contexte précis** du projet
        - Génère des activités **spécifiques au projet** (pas de phases abstraites ou trop générales)
        - Les activités doivent refléter les vrais besoins du projet (ex : pour un projet de site e-commerce → activité "Intégration du système de paiement sécurisé", pas "phase de développement")
        - Pour chaque activité, propose des tâches concrètes, claires et professionnelles, actionnables immédiatement
        - Chaque tâche doit être directement liée à l’objectif du projet et pas une tâche administrative vague
        - Associe des **estimations d’heures réalistes** (2h à 40h par tâche), en te basant sur ton expertise
        - Classe les tâches par **priorité** selon les dépendances logiques

        FORMAT DE RÉPONSE :
        Réponds uniquement en JSON valide :
        {{
            "activities": [
                {{
                    "title": "Nom de l'activité spécifique au projet",
                    "description": "Description claire et adaptée au contexte du projet",
                    "tasks": [
                        {{
                            "title": "Nom de la tâche",
                            "description": "Action concrète à réaliser",
                            "priority": "high|medium|low",
                            "estimated_hours": nombre_entier
                        }}
                    ]
                }}
            ]
        }}
        """
        try:
            response = self.model.generate_content(prompt)
            result_text = self._clean_json_response(response.text)
            parsed_result = json.loads(result_text)
            
            logger.info(f"Gemini successfully analyzed project: {project_title}")
            return parsed_result
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error for project {project_title}: {e}")
            raise Exception(f"Erreur de format de réponse Gemini: {e}")
        except Exception as e:
            logger.error(f"Error analyzing project {project_title}: {e}")
            raise Exception(f"Erreur lors de l'analyse Gemini: {e}")
    
    def generate_project_from_title(self, title: str) -> Dict:
        """Generate complete project using Gemini's knowledge base"""
        
        prompt = f"""
        Tu es Gemini de Google, avec accès à une vaste base de connaissances sur tous les secteurs d'activité.
        À partir de ce simple titre, utilise ton intelligence pour créer un projet complet et cohérent.
        
        TITRE : "{title}"
        
        EN TANT QUE GEMINI :
        - Analyse le titre pour identifier le secteur et les enjeux
        - Utilise tes connaissances pour imaginer un projet réaliste
        - Applique les standards de l'industrie correspondante
        - Crée une structure de projet professionnelle
        
        GÉNÈRE INTELLIGEMMENT :
        1. Une description de projet pertinente basée sur ta compréhension
        2. Des activités adaptées au secteur d'activité identifié
        3. Des tâches concrètes issues de ton expertise
        4. Des estimations d'heures réalistes
        
        JSON UNIQUEMENT :
        {{
            "project": {{
                "title": "{title}",
                "description": "Description intelligente basée sur ton analyse",
                "activities": [
                    {{
                        "title": "Activité adaptée au contexte",
                        "description": "Description basée sur tes connaissances",
                        "tasks": [
                            {{
                                "title": "Tâche issue de ton expertise",
                                "description": "Description professionnelle",
                                "priority": "high|medium|low",
                                "estimated_hours": nombre
                            }}
                        ]
                    }}
                ]
            }}
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result_text = self._clean_json_response(response.text)
            return json.loads(result_text)
        except Exception as e:
            logger.error(f"Error generating project from title: {e}")
            raise Exception(f"Erreur Gemini lors de la génération: {e}")
    
    def create_task_from_chat(self, task_title: str, project_name: str, context: str = "") -> Dict:
        """Create intelligent task using Gemini's understanding"""
        
        prompt = f"""
        Tu es Gemini, l'IA de Google avec une compréhension approfondie des projets et des tâches.
        Utilise ton intelligence pour créer une tâche détaillée et professionnelle.
        
        CONTEXTE :
        Projet : "{project_name}"
        Tâche demandée : "{task_title}"
        Contexte additionnel : {context or "Aucun"}
        
        EN TANT QUE GEMINI :
        - Comprends le contexte du projet pour adapter la tâche
        - Utilise ton expertise pour définir une tâche claire et actionnable
        - Applique les bonnes pratiques de gestion de projet
        - Estime intelligemment la complexité et les heures
        
        CRÉE UNE TÂCHE INTELLIGENTE :
        {{
            "task": {{
                "title": "{task_title}",
                "description": "Description détaillée basée sur ton analyse",
                "priority": "high|medium|low",
                "estimated_hours": estimation_intelligente,
                "dependencies": ["dépendances identifiées si nécessaire"],
                "acceptance_criteria": ["critères basés sur ton expertise"]
            }}
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result_text = self._clean_json_response(response.text)
            return json.loads(result_text)
        except Exception as e:
            logger.error(f"Error creating task from chat: {e}")
            raise Exception(f"Erreur Gemini lors de la création de tâche: {e}")
    
    def enhance_task_details(self, task_title: str, task_description: str, project_context: str) -> Dict:
        """Enhance task using Gemini's expertise"""
        
        prompt = f"""
        Tu es Gemini de Google, expert en optimisation et amélioration de processus.
        Utilise ton intelligence pour enrichir et améliorer cette tâche.
        
        TÂCHE À AMÉLIORER :
        Titre : {task_title}
        Description : {task_description}
        Contexte projet : {project_context}
        
        EN TANT QUE GEMINI :
        - Analyse la tâche dans son contexte pour l'optimiser
        - Utilise tes connaissances pour identifier les améliorations possibles
        - Applique les meilleures pratiques que tu connais
        - Enrichis avec ton expertise multisectorielle
        
        ENRICHIS INTELLIGEMMENT :
        {{
            "enhanced_task": {{
                "title": "{task_title}",
                "description": "Description enrichie avec ton expertise",
                "subtasks": ["sous-tâches identifiées par ton analyse"],
                "required_resources": ["ressources basées sur ta connaissance"],
                "potential_risks": ["risques identifiés par ton expertise"],
                "success_metrics": ["métriques appropriées que tu recommandes"],
                "estimated_hours": estimation_affinée,
                "priority": "priorité ajustée selon ton analyse"
            }}
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result_text = self._clean_json_response(response.text)
            return json.loads(result_text)
        except Exception as e:
            logger.error(f"Error enhancing task details: {e}")
            raise Exception(f"Erreur Gemini lors de l'enrichissement: {e}")
    
    def get_project_recommendations(self, project_title: str, project_description: str, current_activities: List[Dict]) -> Dict:
        """Get intelligent recommendations from Gemini"""
        
        prompt = f"""
        Tu es Gemini, l'IA de Google avec une expertise en optimisation de projets.
        Analyse ce projet et ses activités pour fournir des recommandations intelligentes.
        
        PROJET :
        Titre: {project_title}
        Description: {project_description}
        Activités actuelles: {json.dumps(current_activities, ensure_ascii=False)}
        
        EN TANT QUE GEMINI :
        - Analyse la structure actuelle du projet
        - Identifie les manques, redondances ou optimisations possibles
        - Utilise ton expertise pour suggérer des améliorations
        - Propose des activités ou tâches complémentaires si nécessaire
        
        FOURNIS TES RECOMMANDATIONS :
        {{
            "recommendations": {{
                "overall_assessment": "ton évaluation globale du projet",
                "strengths": ["points forts identifiés"],
                "improvements": ["améliorations suggérées"],
                "missing_activities": ["activités manquantes que tu recommandes"],
                "optimization_tips": ["conseils d'optimisation basés sur ton expertise"],
                "risk_alerts": ["risques potentiels que tu identifies"]
            }}
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result_text = self._clean_json_response(response.text)
            return json.loads(result_text)
        except Exception as e:
            logger.error(f"Error getting recommendations: {e}")
            raise Exception(f"Erreur Gemini lors des recommandations: {e}")

# Global Gemini client instance
gemini_client = GeminiClient()