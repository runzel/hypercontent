"""
Keyword Research Service
Provides advanced keyword research capabilities including:
- Secondary keyword extraction (LSI keywords)
- Keyword metrics (volume, difficulty, CPC)
- Related keyword suggestions
- Question-based keywords
"""

import os
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import Counter
import re

load_dotenv()

class KeywordResearchService:
    """Service for keyword research and analysis"""

    def __init__(self):
        self.serpapi_key = os.getenv('SERPAPI_KEY')
        self.dataforseo_login = os.getenv('DATAFORSEO_LOGIN')
        self.dataforseo_password = os.getenv('DATAFORSEO_PASSWORD')

    def extract_lsi_keywords(self, content_list: List[str], primary_keyword: str, top_n: int = 20) -> List[Dict]:
        """
        Extract LSI (Latent Semantic Indexing) keywords from content
        Uses TF-IDF to find semantically related terms

        Args:
            content_list: List of content strings to analyze
            primary_keyword: The main keyword to find related terms for
            top_n: Number of LSI keywords to return

        Returns:
            List of dictionaries with LSI keywords and their scores
        """
        if not content_list:
            return []

        # Combine all content
        combined_content = ' '.join(content_list)

        # Initialize TF-IDF vectorizer
        vectorizer = TfidfVectorizer(
            max_features=100,
            stop_words='english',
            ngram_range=(1, 3),  # Include unigrams, bigrams, and trigrams
            min_df=1,
            max_df=0.8
        )

        try:
            # Fit and transform the content
            tfidf_matrix = vectorizer.fit_transform(content_list)
            feature_names = vectorizer.get_feature_names_out()

            # Calculate average TF-IDF scores across all documents
            avg_scores = tfidf_matrix.mean(axis=0).A1

            # Create keyword-score pairs
            keyword_scores = []
            primary_lower = primary_keyword.lower()

            for idx, score in enumerate(avg_scores):
                keyword = feature_names[idx]
                # Exclude the primary keyword itself
                if keyword.lower() != primary_lower and score > 0:
                    keyword_scores.append({
                        'keyword': keyword,
                        'relevance_score': round(float(score), 4),
                        'type': 'lsi'
                    })

            # Sort by relevance score and return top N
            keyword_scores.sort(key=lambda x: x['relevance_score'], reverse=True)
            return keyword_scores[:top_n]

        except Exception as e:
            print(f"Error extracting LSI keywords: {e}")
            return []

    def extract_co_occurring_keywords(self, content: str, primary_keyword: str, window_size: int = 50, top_n: int = 15) -> List[Dict]:
        """
        Extract keywords that frequently co-occur with the primary keyword

        Args:
            content: Text content to analyze
            primary_keyword: Main keyword to find co-occurrences for
            window_size: Number of words around primary keyword to consider
            top_n: Number of co-occurring keywords to return

        Returns:
            List of co-occurring keywords with frequency
        """
        try:
            # Tokenize and clean
            words = word_tokenize(content.lower())
            stop_words = set(stopwords.words('english'))

            # Find positions of primary keyword
            primary_lower = primary_keyword.lower()
            primary_positions = [i for i, word in enumerate(words) if primary_lower in word]

            # Collect words within window of primary keyword
            co_occurring_words = []
            for pos in primary_positions:
                start = max(0, pos - window_size)
                end = min(len(words), pos + window_size + 1)
                window_words = words[start:end]

                # Filter out stopwords and non-alphabetic
                filtered_words = [
                    w for w in window_words
                    if w.isalpha() and w not in stop_words and w != primary_lower
                ]
                co_occurring_words.extend(filtered_words)

            # Count frequencies
            word_freq = Counter(co_occurring_words)

            # Return top N with frequency
            top_words = word_freq.most_common(top_n)
            return [
                {
                    'keyword': word,
                    'frequency': freq,
                    'type': 'co_occurring'
                }
                for word, freq in top_words
            ]

        except Exception as e:
            print(f"Error extracting co-occurring keywords: {e}")
            return []

    def extract_question_keywords(self, autocomplete_suggestions: List[str]) -> List[Dict]:
        """
        Extract question-based keywords from autocomplete suggestions

        Args:
            autocomplete_suggestions: List of autocomplete suggestions

        Returns:
            List of question keywords
        """
        question_words = ['what', 'why', 'how', 'when', 'where', 'who', 'which', 'can', 'is', 'are', 'do', 'does']

        question_keywords = []
        for suggestion in autocomplete_suggestions:
            suggestion_lower = suggestion.lower()
            if any(suggestion_lower.startswith(q) for q in question_words):
                question_keywords.append({
                    'keyword': suggestion,
                    'type': 'question',
                    'intent': self._classify_question_intent(suggestion_lower)
                })

        return question_keywords

    def _classify_question_intent(self, question: str) -> str:
        """Classify the intent of a question keyword"""
        if question.startswith(('what', 'which')):
            return 'informational'
        elif question.startswith(('how',)):
            return 'instructional'
        elif question.startswith(('why',)):
            return 'analytical'
        elif question.startswith(('where', 'when')):
            return 'locational'
        elif question.startswith(('can', 'is', 'are', 'do', 'does')):
            return 'verification'
        else:
            return 'general'

    def get_keyword_metrics_dataforseo(self, keywords: List[str], location: str = "United States") -> List[Dict]:
        """
        Get keyword metrics (volume, difficulty, CPC) from DataForSEO API

        Args:
            keywords: List of keywords to get metrics for
            location: Target location for keyword data

        Returns:
            List of keyword metrics
        """
        if not self.dataforseo_login or not self.dataforseo_password:
            print("DataForSEO credentials not configured")
            return []

        try:
            # DataForSEO API endpoint
            url = "https://api.dataforseo.com/v3/keywords_data/google_ads/search_volume/live"

            # Prepare request
            auth = (self.dataforseo_login, self.dataforseo_password)
            headers = {'Content-Type': 'application/json'}

            payload = [{
                "keywords": keywords[:100],  # Limit to 100 keywords per request
                "location_name": location,
                "language_name": "English"
            }]

            response = requests.post(url, json=payload, auth=auth, headers=headers)

            if response.status_code == 200:
                data = response.json()
                if data.get('tasks') and data['tasks'][0].get('result'):
                    results = data['tasks'][0]['result']
                    return [
                        {
                            'keyword': item.get('keyword'),
                            'search_volume': item.get('search_volume', 0),
                            'competition': item.get('competition', 'N/A'),
                            'cpc': item.get('cpc', 0),
                            'type': 'metric'
                        }
                        for item in results if item
                    ]
            else:
                print(f"DataForSEO API error: {response.status_code}")

        except Exception as e:
            print(f"Error fetching keyword metrics: {e}")

        return []

    def get_related_keywords_serpapi(self, keyword: str, location: str = "us") -> List[Dict]:
        """
        Get related keywords from Google using SerpAPI

        Args:
            keyword: Primary keyword
            location: Target location code (e.g., 'us', 'uk')

        Returns:
            List of related keywords
        """
        if not self.serpapi_key:
            print("SERPAPI_KEY not configured")
            return []

        try:
            from serpapi import GoogleSearch

            search = GoogleSearch({
                "api_key": self.serpapi_key,
                "engine": "google",
                "q": keyword,
                "gl": location,
                "num": 10
            })

            results = search.get_dict()
            related_keywords = []

            # Extract related searches
            if 'related_searches' in results:
                for item in results['related_searches']:
                    related_keywords.append({
                        'keyword': item.get('query', ''),
                        'type': 'related_search'
                    })

            # Extract "People also ask" questions
            if 'related_questions' in results:
                for item in results['related_questions']:
                    related_keywords.append({
                        'keyword': item.get('question', ''),
                        'type': 'people_also_ask',
                        'snippet': item.get('snippet', '')
                    })

            return related_keywords

        except Exception as e:
            print(f"Error fetching related keywords: {e}")
            return []

    def analyze_keyword_difficulty(self, keyword: str, competitors_content: List[str]) -> Dict:
        """
        Analyze keyword difficulty based on competitor content

        Args:
            keyword: Target keyword
            competitors_content: List of competitor content

        Returns:
            Dictionary with difficulty metrics
        """
        keyword_lower = keyword.lower()

        # Count keyword occurrences in competitor content
        occurrences = []
        for content in competitors_content:
            count = content.lower().count(keyword_lower)
            words = len(content.split())
            density = (count / words * 100) if words > 0 else 0
            occurrences.append({
                'count': count,
                'density': round(density, 2)
            })

        if not occurrences:
            return {}

        # Calculate average metrics
        avg_count = sum(o['count'] for o in occurrences) / len(occurrences)
        avg_density = sum(o['density'] for o in occurrences) / len(occurrences)

        # Determine difficulty level
        if avg_count < 3 and avg_density < 0.5:
            difficulty = 'Easy'
        elif avg_count < 8 and avg_density < 1.5:
            difficulty = 'Medium'
        else:
            difficulty = 'Hard'

        return {
            'keyword': keyword,
            'difficulty': difficulty,
            'avg_keyword_count': round(avg_count, 2),
            'avg_keyword_density': round(avg_density, 2),
            'competitor_usage': occurrences
        }

    def get_secondary_keywords_comprehensive(
        self,
        primary_keyword: str,
        content_list: List[str],
        autocomplete_suggestions: List[str] = None,
        include_metrics: bool = False
    ) -> Dict:
        """
        Get comprehensive secondary keyword analysis

        Args:
            primary_keyword: Main target keyword
            content_list: List of competitor content to analyze
            autocomplete_suggestions: Google autocomplete suggestions
            include_metrics: Whether to fetch keyword metrics (requires API)

        Returns:
            Dictionary with all secondary keyword data
        """
        result = {
            'primary_keyword': primary_keyword,
            'lsi_keywords': [],
            'co_occurring_keywords': [],
            'question_keywords': [],
            'related_keywords': [],
            'keyword_difficulty': {}
        }

        # Extract LSI keywords
        if content_list:
            result['lsi_keywords'] = self.extract_lsi_keywords(content_list, primary_keyword)

            # Extract co-occurring keywords from combined content
            combined_content = ' '.join(content_list)
            result['co_occurring_keywords'] = self.extract_co_occurring_keywords(
                combined_content,
                primary_keyword
            )

            # Analyze keyword difficulty
            result['keyword_difficulty'] = self.analyze_keyword_difficulty(
                primary_keyword,
                content_list
            )

        # Extract question keywords
        if autocomplete_suggestions:
            result['question_keywords'] = self.extract_question_keywords(
                autocomplete_suggestions
            )

        # Get related keywords from SERP
        result['related_keywords'] = self.get_related_keywords_serpapi(primary_keyword)

        # Get keyword metrics if requested
        if include_metrics:
            all_keywords = [primary_keyword]
            all_keywords.extend([k['keyword'] for k in result['lsi_keywords'][:10]])
            all_keywords.extend([k['keyword'] for k in result['question_keywords'][:10]])

            metrics = self.get_keyword_metrics_dataforseo(all_keywords)
            result['keyword_metrics'] = metrics

        return result
