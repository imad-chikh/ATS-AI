import spacy
from typing import List, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import logging

logger = logging.getLogger(__name__)

class MLService:
    _nlp = None
    
    @classmethod
    def load_model(cls):
        """Lazy load Spacy model to avoid overhead if not used."""
        if cls._nlp is None:
            try:
                cls._nlp = spacy.load("en_core_web_sm")
                logger.info("Spacy en_core_web_sm loaded successfully.")
            except OSError:
                logger.warning("Spacy model not found. Downloading...")
                from spacy.cli import download
                download("en_core_web_sm")
                cls._nlp = spacy.load("en_core_web_sm")

    @classmethod
    def extract_entities(cls, text: str) -> Dict[str, List[str]]:
        """
        Extracts Named Entities (ORG, PERSON, DATE, GPE) from text.
        Useful for structured resume parsing.
        """
        cls.load_model()
        doc = cls._nlp(text)
        entities = {"ORG": [], "PERSON": [], "GPE": [], "DATE": []}
        
        for ent in doc.ents:
            if ent.label_ in entities:
                entities[ent.label_].append(ent.text)
                
        # Deduplicate
        for key in entities:
            entities[key] = list(set(entities[key]))
            
        return entities

    @staticmethod
    def calculate_semantic_score(job_text: str, candidate_text: str) -> float:
        """
        Calculates cosine similarity between Job and Candidate using TF-IDF.
        This captures topic overlap better than exact keyword matching.
        """
        if not job_text or not candidate_text:
            return 0.0
            
        # Create corpus
        corpus = [job_text, candidate_text]
        
        # Calculate TF-IDF
        vectorizer = TfidfVectorizer(stop_words='english')
        try:
            tfidf_matrix = vectorizer.fit_transform(corpus)
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            return float(similarity[0][0]) * 100.0
        except ValueError:
            # Handle empty vocab case
            return 0.0
