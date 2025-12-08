"""
SERP Analysis Module with Spacy Integration

This module provides advanced SERP analysis capabilities including:
1. Entity extraction (nouns, adjectives, verbs, named entities)
2. Heading relevance scoring using Transformers
3. Related searches with semantic clustering
"""

import spacy
import requests
import httpx
from typing import List, Dict, Any, Optional
from collections import Counter
import pandas as pd
from transformers import pipeline
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

class SpacySerpAnalyzer:
    """
    SERP Analyzer using Spacy for NLP analysis
    """

    def __init__(self, model_name: str = "en_core_web_sm"):
        """Initialize the analyzer with a Spacy model"""
        self.nlp = None
        self.model_name = model_name
        self._load_model()

    def _load_model(self):
        """Load Spacy model (lazy loading)"""
        try:
            self.nlp = spacy.load(self.model_name)
        except OSError:
            print(f"Model {self.model_name} not found. Please download it first.")
            print(f"Run: python -m spacy download {self.model_name}")
            self.nlp = None

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract nouns, adjectives, verbs, and named entities from text

        Args:
            text: Input text to analyze

        Returns:
            Dictionary containing extracted linguistic features
        """
        if not self.nlp:
            return {"error": "Spacy model not loaded"}

        doc = self.nlp(text)

        nouns = []
        adjectives = []
        verbs = []
        entities = []

        # Extract POS tags
        for token in doc:
            if token.pos_ == "NOUN":
                nouns.append(token.lemma_)
            elif token.pos_ == "ADJ":
                adjectives.append(token.lemma_)
            elif token.pos_ == "VERB":
                verbs.append(token.lemma_)

        # Extract named entities
        for ent in doc.ents:
            entities.append({
                "text": ent.text,
                "label": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char
            })

        # Count frequencies
        noun_freq = Counter(nouns).most_common(20)
        adj_freq = Counter(adjectives).most_common(20)
        verb_freq = Counter(verbs).most_common(20)

        return {
            "nouns": [{"word": word, "count": count} for word, count in noun_freq],
            "adjectives": [{"word": word, "count": count} for word, count in adj_freq],
            "verbs": [{"word": word, "count": count} for word, count in verb_freq],
            "entities": entities,
            "total_tokens": len(doc),
            "total_sentences": len(list(doc.sents))
        }

    def analyze_multiple_contents(self, contents: List[str]) -> Dict[str, Any]:
        """
        Analyze multiple SERP content pieces and aggregate results

        Args:
            contents: List of text contents from SERP results

        Returns:
            Aggregated analysis results
        """
        all_nouns = []
        all_adjectives = []
        all_verbs = []
        all_entities = []

        for content in contents:
            result = self.extract_entities(content)
            if "error" not in result:
                all_nouns.extend([item["word"] for item in result["nouns"]])
                all_adjectives.extend([item["word"] for item in result["adjectives"]])
                all_verbs.extend([item["word"] for item in result["verbs"]])
                all_entities.extend(result["entities"])

        # Aggregate and count
        noun_freq = Counter(all_nouns).most_common(30)
        adj_freq = Counter(all_adjectives).most_common(30)
        verb_freq = Counter(all_verbs).most_common(30)

        # Count entity types
        entity_types = Counter([ent["label"] for ent in all_entities])

        return {
            "top_nouns": [{"word": word, "count": count} for word, count in noun_freq],
            "top_adjectives": [{"word": word, "count": count} for word, count in adj_freq],
            "top_verbs": [{"word": word, "count": count} for word, count in verb_freq],
            "entity_types": dict(entity_types),
            "total_entities": len(all_entities),
            "unique_entities": len(set([ent["text"] for ent in all_entities]))
        }


class HeadingScorer:
    """
    Score headings for relevance using Transformers
    """

    def __init__(self):
        """Initialize the heading scorer"""
        self.similarity_model = None
        self._load_model()

    def _load_model(self):
        """Load the similarity model (lazy loading)"""
        try:
            # Using a lightweight model for text similarity
            from sentence_transformers import SentenceTransformer
            self.similarity_model = SentenceTransformer('all-MiniLM-L6-v2')
        except ImportError:
            print("sentence-transformers not installed. Using alternative method.")
            self.similarity_model = None

    def score_headings(self, keyword: str, headings: List[str]) -> List[Dict[str, Any]]:
        """
        Score headings based on relevance to keyword

        Args:
            keyword: Target keyword
            headings: List of heading texts

        Returns:
            List of headings with relevance scores
        """
        if not headings:
            return []

        scored_headings = []

        if self.similarity_model:
            # Use semantic similarity
            keyword_embedding = self.similarity_model.encode([keyword])
            heading_embeddings = self.similarity_model.encode(headings)

            from sklearn.metrics.pairwise import cosine_similarity
            similarities = cosine_similarity(keyword_embedding, heading_embeddings)[0]

            for heading, score in zip(headings, similarities):
                scored_headings.append({
                    "heading": heading,
                    "score": float(score),
                    "relevance": "high" if score > 0.5 else "medium" if score > 0.3 else "low"
                })
        else:
            # Fallback to simple keyword matching
            for heading in headings:
                score = self._simple_similarity(keyword, heading)
                scored_headings.append({
                    "heading": heading,
                    "score": score,
                    "relevance": "high" if score > 0.5 else "medium" if score > 0.3 else "low"
                })

        # Sort by score descending
        scored_headings.sort(key=lambda x: x["score"], reverse=True)

        return scored_headings

    def _simple_similarity(self, text1: str, text2: str) -> float:
        """Simple similarity based on word overlap"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())

        if not words1 or not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union) if union else 0.0


class RelatedSearchAnalyzer:
    """
    Analyze related searches with semantic clustering
    """

    def __init__(self):
        """Initialize the analyzer"""
        self.vectorizer = TfidfVectorizer(max_features=100)

    def cluster_searches(self, searches: List[str], n_clusters: int = 5) -> Dict[str, Any]:
        """
        Cluster related searches using K-means

        Args:
            searches: List of search queries
            n_clusters: Number of clusters to create

        Returns:
            Clustered searches with labels
        """
        if len(searches) < n_clusters:
            n_clusters = max(2, len(searches) // 2)

        # Vectorize searches
        try:
            X = self.vectorizer.fit_transform(searches)

            # Cluster
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            labels = kmeans.fit_predict(X)

            # Organize into clusters
            clusters = {}
            for i, search in enumerate(searches):
                cluster_id = int(labels[i])
                if cluster_id not in clusters:
                    clusters[cluster_id] = []
                clusters[cluster_id].append(search)

            # Get top terms for each cluster
            cluster_terms = {}
            feature_names = self.vectorizer.get_feature_names_out()

            for cluster_id in range(n_clusters):
                center = kmeans.cluster_centers_[cluster_id]
                top_indices = center.argsort()[-5:][::-1]
                cluster_terms[cluster_id] = [feature_names[i] for i in top_indices]

            return {
                "clusters": [
                    {
                        "id": cluster_id,
                        "searches": cluster_searches,
                        "top_terms": cluster_terms.get(cluster_id, []),
                        "size": len(cluster_searches)
                    }
                    for cluster_id, cluster_searches in clusters.items()
                ],
                "total_searches": len(searches),
                "n_clusters": n_clusters
            }
        except Exception as e:
            return {
                "error": str(e),
                "searches": searches
            }


class SpaceSerpAPI:
    """
    Integration with SpaceSERP API
    Note: SpaceSERP is a Google SERP API alternative
    """

    def __init__(self, api_key: Optional[str] = None):
        """Initialize SpaceSERP API client"""
        self.api_key = api_key
        self.base_url = "https://api.spaceserp.com/google/search"

    async def search(self, query: str, **kwargs) -> Dict[str, Any]:
        """
        Perform a search using SpaceSERP API

        Args:
            query: Search query
            **kwargs: Additional search parameters

        Returns:
            Search results
        """
        if not self.api_key:
            return {"error": "SpaceSERP API key not configured"}

        params = {
            "apiKey": self.api_key,
            "q": query,
            **kwargs
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                return response.json()
        except Exception as e:
            return {"error": f"SpaceSERP API error: {str(e)}"}

    def search_sync(self, query: str, **kwargs) -> Dict[str, Any]:
        """
        Synchronous version of search

        Args:
            query: Search query
            **kwargs: Additional search parameters

        Returns:
            Search results
        """
        if not self.api_key:
            return {"error": "SpaceSERP API key not configured"}

        params = {
            "apiKey": self.api_key,
            "q": query,
            **kwargs
        }

        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": f"SpaceSERP API error: {str(e)}"}


def analyze_serp_content(content: str, keyword: str) -> Dict[str, Any]:
    """
    Convenience function to analyze SERP content

    Args:
        content: Content text
        keyword: Target keyword

    Returns:
        Analysis results
    """
    analyzer = SpacySerpAnalyzer()
    entities = analyzer.extract_entities(content)

    return {
        "keyword": keyword,
        "entities": entities
    }
