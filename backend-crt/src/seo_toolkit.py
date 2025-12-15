"""
Comprehensive SEO Toolkit

This module provides advanced SEO analysis and web scraping capabilities using
essential Python libraries for SEO professionals.

Libraries used:
- requests: HTTP requests and header analysis
- BeautifulSoup4: HTML/XML parsing
- pandas: Data manipulation and analysis
- scikit-learn: Machine learning for keyword clustering
- spaCy/NLTK: Natural Language Processing
- sumy: Automatic text summarization
- re: Regular expressions for pattern matching
- textstat: Readability analysis
- validators: URL and data validation
"""

import re
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional, Tuple
from urllib.parse import urlparse, urljoin
from collections import Counter
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
import spacy
import nltk
from nltk.util import ngrams
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
import textstat
import validators
import json
from datetime import datetime


class SEOMetaAnalyzer:
    """
    Analyze meta tags, structured data, and on-page SEO elements
    """

    def __init__(self):
        self.user_agent = 'Mozilla/5.0 (compatible; SEO-Bot/1.0)'

    def analyze_page(self, url: str) -> Dict[str, Any]:
        """
        Comprehensive on-page SEO analysis

        Args:
            url: URL to analyze

        Returns:
            Dictionary containing all SEO metrics
        """
        if not validators.url(url):
            return {"error": "Invalid URL"}

        try:
            response = requests.get(url, headers={'User-Agent': self.user_agent}, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            return {
                "url": url,
                "status_code": response.status_code,
                "meta_tags": self._extract_meta_tags(soup),
                "headings": self._extract_headings(soup),
                "structured_data": self._extract_structured_data(soup),
                "images": self._analyze_images(soup),
                "links": self._analyze_links(soup, url),
                "content_stats": self._analyze_content(soup),
                "technical_seo": self._technical_analysis(response, soup),
                "analyzed_at": datetime.utcnow().isoformat()
            }

        except requests.RequestException as e:
            return {"error": f"Failed to fetch URL: {str(e)}"}

    def _extract_meta_tags(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract and analyze meta tags"""
        meta_tags = {}

        # Title
        title = soup.find('title')
        meta_tags['title'] = {
            'content': title.string if title else None,
            'length': len(title.string) if title and title.string else 0,
            'optimal': 30 <= len(title.string) <= 60 if title and title.string else False
        }

        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        meta_tags['description'] = {
            'content': meta_desc.get('content') if meta_desc else None,
            'length': len(meta_desc.get('content', '')) if meta_desc else 0,
            'optimal': 120 <= len(meta_desc.get('content', '')) <= 160 if meta_desc else False
        }

        # Meta keywords (deprecated but still analyzed)
        meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
        meta_tags['keywords'] = meta_keywords.get('content') if meta_keywords else None

        # Robots meta tag
        robots = soup.find('meta', attrs={'name': 'robots'})
        meta_tags['robots'] = robots.get('content') if robots else None

        # Canonical URL
        canonical = soup.find('link', attrs={'rel': 'canonical'})
        meta_tags['canonical'] = canonical.get('href') if canonical else None

        # Open Graph tags
        og_tags = {}
        for tag in soup.find_all('meta', attrs={'property': re.compile(r'^og:')}):
            og_tags[tag.get('property')] = tag.get('content')
        meta_tags['open_graph'] = og_tags

        # Twitter Card tags
        twitter_tags = {}
        for tag in soup.find_all('meta', attrs={'name': re.compile(r'^twitter:')}):
            twitter_tags[tag.get('name')] = tag.get('content')
        meta_tags['twitter'] = twitter_tags

        # Language
        html_tag = soup.find('html')
        meta_tags['language'] = html_tag.get('lang') if html_tag else None

        return meta_tags

    def _extract_headings(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract and analyze heading structure"""
        headings = {
            'h1': [],
            'h2': [],
            'h3': [],
            'h4': [],
            'h5': [],
            'h6': []
        }

        for i in range(1, 7):
            tag = f'h{i}'
            for heading in soup.find_all(tag):
                text = heading.get_text(strip=True)
                headings[tag].append({
                    'text': text,
                    'length': len(text)
                })

        # Analysis
        h1_count = len(headings['h1'])
        return {
            'headings': headings,
            'h1_count': h1_count,
            'h1_optimal': h1_count == 1,
            'total_headings': sum(len(h) for h in headings.values()),
            'hierarchy_issues': self._check_heading_hierarchy(headings)
        }

    def _check_heading_hierarchy(self, headings: Dict) -> List[str]:
        """Check for heading hierarchy issues"""
        issues = []

        if len(headings['h1']) == 0:
            issues.append("Missing H1 tag")
        elif len(headings['h1']) > 1:
            issues.append(f"Multiple H1 tags ({len(headings['h1'])})")

        return issues

    def _extract_structured_data(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract Schema.org structured data (JSON-LD)"""
        structured_data = []

        # JSON-LD
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                data = json.loads(script.string)
                structured_data.append({
                    'type': 'json-ld',
                    'data': data
                })
            except json.JSONDecodeError:
                pass

        return structured_data

    def _analyze_images(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze images for SEO"""
        images = soup.find_all('img')

        images_data = []
        missing_alt = 0
        missing_title = 0

        for img in images:
            alt = img.get('alt', '')
            src = img.get('src', '')

            if not alt:
                missing_alt += 1

            images_data.append({
                'src': src,
                'alt': alt,
                'title': img.get('title', ''),
                'has_alt': bool(alt),
                'alt_length': len(alt)
            })

        return {
            'total_images': len(images),
            'missing_alt': missing_alt,
            'alt_coverage': ((len(images) - missing_alt) / len(images) * 100) if images else 0,
            'images': images_data[:50]  # Limit to first 50
        }

    def _analyze_links(self, soup: BeautifulSoup, base_url: str) -> Dict[str, Any]:
        """Analyze internal and external links"""
        links = soup.find_all('a', href=True)

        internal_links = []
        external_links = []
        broken_links = []

        base_domain = urlparse(base_url).netloc

        for link in links:
            href = link.get('href', '')
            text = link.get_text(strip=True)

            # Make absolute URL
            absolute_url = urljoin(base_url, href)
            link_domain = urlparse(absolute_url).netloc

            link_data = {
                'href': href,
                'absolute_url': absolute_url,
                'text': text,
                'rel': link.get('rel', []),
                'title': link.get('title', ''),
                'is_nofollow': 'nofollow' in link.get('rel', [])
            }

            if link_domain == base_domain:
                internal_links.append(link_data)
            else:
                external_links.append(link_data)

        return {
            'total_links': len(links),
            'internal_links': len(internal_links),
            'external_links': len(external_links),
            'internal_link_details': internal_links[:100],  # Limit
            'external_link_details': external_links[:100],  # Limit
            'nofollow_count': sum(1 for link in links if 'nofollow' in link.get('rel', []))
        }

    def _analyze_content(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Analyze page content"""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        text = soup.get_text(separator=' ', strip=True)

        # Word count
        words = text.split()
        word_count = len(words)

        # Readability
        readability_scores = {
            'flesch_reading_ease': textstat.flesch_reading_ease(text),
            'flesch_kincaid_grade': textstat.flesch_kincaid_grade(text),
            'gunning_fog': textstat.gunning_fog(text),
            'smog_index': textstat.smog_index(text),
            'automated_readability_index': textstat.automated_readability_index(text),
            'coleman_liau_index': textstat.coleman_liau_index(text)
        }

        return {
            'word_count': word_count,
            'character_count': len(text),
            'sentence_count': textstat.sentence_count(text),
            'avg_sentence_length': textstat.avg_sentence_length(text),
            'readability': readability_scores,
            'readability_grade': self._interpret_readability(readability_scores['flesch_reading_ease'])
        }

    def _interpret_readability(self, flesch_score: float) -> str:
        """Interpret Flesch Reading Ease score"""
        if flesch_score >= 90:
            return "Very Easy (5th grade)"
        elif flesch_score >= 80:
            return "Easy (6th grade)"
        elif flesch_score >= 70:
            return "Fairly Easy (7th grade)"
        elif flesch_score >= 60:
            return "Standard (8th-9th grade)"
        elif flesch_score >= 50:
            return "Fairly Difficult (10th-12th grade)"
        elif flesch_score >= 30:
            return "Difficult (College)"
        else:
            return "Very Difficult (College graduate)"

    def _technical_analysis(self, response: requests.Response, soup: BeautifulSoup) -> Dict[str, Any]:
        """Technical SEO analysis"""
        return {
            'response_time_ms': int(response.elapsed.total_seconds() * 1000),
            'content_type': response.headers.get('content-type'),
            'content_length': len(response.content),
            'server': response.headers.get('server'),
            'has_https': response.url.startswith('https://'),
            'mobile_viewport': bool(soup.find('meta', attrs={'name': 'viewport'})),
            'charset': self._extract_charset(soup),
            'redirects': len(response.history),
            'final_url': response.url
        }

    def _extract_charset(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract charset from meta tags"""
        charset_meta = soup.find('meta', charset=True)
        if charset_meta:
            return charset_meta.get('charset')

        http_equiv = soup.find('meta', attrs={'http-equiv': 'Content-Type'})
        if http_equiv:
            content = http_equiv.get('content', '')
            match = re.search(r'charset=([^\s;]+)', content)
            if match:
                return match.group(1)

        return None


class KeywordAnalyzer:
    """
    Advanced keyword analysis using TF-IDF, clustering, and NLP
    """

    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            self.nlp = None

    def analyze_keyword_density(self, text: str, target_keywords: List[str]) -> Dict[str, Any]:
        """
        Analyze keyword density for target keywords

        Args:
            text: Content text
            target_keywords: List of target keywords

        Returns:
            Keyword density analysis
        """
        text_lower = text.lower()
        words = text_lower.split()
        total_words = len(words)

        densities = {}

        for keyword in target_keywords:
            keyword_lower = keyword.lower()
            count = text_lower.count(keyword_lower)

            # Calculate density
            density = (count / total_words * 100) if total_words > 0 else 0

            densities[keyword] = {
                'count': count,
                'density_percent': round(density, 2),
                'optimal': 1.0 <= density <= 3.0,  # SEO best practice
                'recommendation': self._get_density_recommendation(density)
            }

        return {
            'total_words': total_words,
            'keyword_densities': densities
        }

    def _get_density_recommendation(self, density: float) -> str:
        """Get recommendation based on keyword density"""
        if density == 0:
            return "Keyword not found. Consider adding it naturally."
        elif density < 0.5:
            return "Very low density. Consider increasing usage."
        elif density < 1.0:
            return "Low density. Could be increased slightly."
        elif density <= 3.0:
            return "Optimal density range."
        elif density <= 5.0:
            return "High density. Risk of keyword stuffing."
        else:
            return "Very high density. Likely keyword stuffing - reduce usage."

    def extract_tfidf_keywords(self, documents: List[str], max_features: int = 50) -> pd.DataFrame:
        """
        Extract keywords using TF-IDF

        Args:
            documents: List of text documents
            max_features: Maximum number of features to extract

        Returns:
            DataFrame with TF-IDF scores
        """
        vectorizer = TfidfVectorizer(
            max_features=max_features,
            stop_words='english',
            ngram_range=(1, 3)  # Unigrams to trigrams
        )

        try:
            tfidf_matrix = vectorizer.fit_transform(documents)
            feature_names = vectorizer.get_feature_names_out()

            # Calculate average TF-IDF score for each term
            avg_scores = tfidf_matrix.mean(axis=0).A1
            df = pd.DataFrame({
                'keyword': feature_names,
                'tfidf_score': avg_scores
            }).sort_values('tfidf_score', ascending=False)

            return df

        except Exception as e:
            return pd.DataFrame({'error': [str(e)]})

    def cluster_keywords(self, keywords: List[str], n_clusters: int = 5) -> Dict[str, Any]:
        """
        Cluster keywords by semantic similarity

        Args:
            keywords: List of keywords
            n_clusters: Number of clusters

        Returns:
            Clustered keywords
        """
        if len(keywords) < n_clusters:
            n_clusters = max(2, len(keywords) // 2)

        vectorizer = TfidfVectorizer()
        try:
            X = vectorizer.fit_transform(keywords)
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            labels = kmeans.fit_predict(X)

            clusters = {}
            for i, keyword in enumerate(keywords):
                cluster_id = int(labels[i])
                if cluster_id not in clusters:
                    clusters[cluster_id] = []
                clusters[cluster_id].append(keyword)

            return {
                'clusters': [
                    {'id': cid, 'keywords': kws, 'size': len(kws)}
                    for cid, kws in clusters.items()
                ],
                'n_clusters': n_clusters
            }

        except Exception as e:
            return {'error': str(e)}

    def extract_ngrams(self, text: str, n: int = 2, top_n: int = 20) -> List[Tuple[str, int]]:
        """
        Extract n-grams from text

        Args:
            text: Input text
            n: N-gram size (2 for bigrams, 3 for trigrams)
            top_n: Number of top n-grams to return

        Returns:
            List of (n-gram, frequency) tuples
        """
        # Tokenize
        tokens = nltk.word_tokenize(text.lower())

        # Remove stopwords and punctuation
        stop_words = set(nltk.corpus.stopwords.words('english'))
        tokens = [t for t in tokens if t.isalnum() and t not in stop_words]

        # Generate n-grams
        n_grams = list(ngrams(tokens, n))

        # Count frequencies
        ngram_freq = Counter(n_grams)

        # Convert tuples to strings
        result = [(' '.join(gram), freq) for gram, freq in ngram_freq.most_common(top_n)]

        return result


class ContentSummarizer:
    """
    Generate text summaries for meta descriptions using Sumy
    """

    def __init__(self):
        self.summarizer = LsaSummarizer()

    def generate_meta_description(self, text: str, max_length: int = 155) -> str:
        """
        Generate SEO-friendly meta description

        Args:
            text: Source text
            max_length: Maximum length in characters

        Returns:
            Generated meta description
        """
        # Parse text
        parser = PlaintextParser.from_string(text, Tokenizer("english"))

        # Generate summary (2 sentences)
        summary_sentences = self.summarizer(parser.document, 2)

        # Combine sentences
        summary = ' '.join([str(sentence) for sentence in summary_sentences])

        # Truncate to max_length
        if len(summary) > max_length:
            summary = summary[:max_length-3] + '...'

        return summary

    def summarize_content(self, text: str, sentence_count: int = 5) -> str:
        """
        Generate longer content summary

        Args:
            text: Source text
            sentence_count: Number of sentences in summary

        Returns:
            Text summary
        """
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        summary_sentences = self.summarizer(parser.document, sentence_count)

        return ' '.join([str(sentence) for sentence in summary_sentences])


class TechnicalSEOAnalyzer:
    """
    Technical SEO analysis (robots.txt, sitemaps, etc.)
    """

    def __init__(self):
        self.user_agent = 'Mozilla/5.0 (compatible; SEO-Bot/1.0)'

    def analyze_robots_txt(self, domain: str) -> Dict[str, Any]:
        """
        Analyze robots.txt file

        Args:
            domain: Website domain

        Returns:
            Robots.txt analysis
        """
        if not domain.startswith('http'):
            domain = f'https://{domain}'

        robots_url = urljoin(domain, '/robots.txt')

        try:
            response = requests.get(robots_url, headers={'User-Agent': self.user_agent}, timeout=10)

            if response.status_code == 200:
                content = response.text
                return {
                    'exists': True,
                    'url': robots_url,
                    'content': content,
                    'sitemaps': self._extract_sitemaps(content),
                    'user_agents': self._extract_user_agents(content),
                    'disallow_rules': self._extract_disallow_rules(content),
                    'size_bytes': len(content)
                }
            else:
                return {
                    'exists': False,
                    'url': robots_url,
                    'status_code': response.status_code
                }

        except Exception as e:
            return {
                'exists': False,
                'error': str(e)
            }

    def _extract_sitemaps(self, robots_content: str) -> List[str]:
        """Extract sitemap URLs from robots.txt"""
        sitemaps = []
        for line in robots_content.split('\n'):
            if line.lower().startswith('sitemap:'):
                sitemap_url = line.split(':', 1)[1].strip()
                sitemaps.append(sitemap_url)
        return sitemaps

    def _extract_user_agents(self, robots_content: str) -> List[str]:
        """Extract user-agent directives"""
        user_agents = []
        for line in robots_content.split('\n'):
            if line.lower().startswith('user-agent:'):
                ua = line.split(':', 1)[1].strip()
                user_agents.append(ua)
        return list(set(user_agents))

    def _extract_disallow_rules(self, robots_content: str) -> List[str]:
        """Extract disallow rules"""
        rules = []
        for line in robots_content.split('\n'):
            if line.lower().startswith('disallow:'):
                rule = line.split(':', 1)[1].strip()
                if rule:
                    rules.append(rule)
        return rules

    def analyze_sitemap(self, sitemap_url: str) -> Dict[str, Any]:
        """
        Analyze XML sitemap

        Args:
            sitemap_url: URL of sitemap

        Returns:
            Sitemap analysis
        """
        try:
            response = requests.get(sitemap_url, headers={'User-Agent': self.user_agent}, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'xml')

            # Count URLs
            urls = soup.find_all('url')
            url_count = len(urls)

            # Extract sample URLs
            sample_urls = []
            for url in urls[:10]:
                loc = url.find('loc')
                lastmod = url.find('lastmod')
                changefreq = url.find('changefreq')
                priority = url.find('priority')

                sample_urls.append({
                    'loc': loc.text if loc else None,
                    'lastmod': lastmod.text if lastmod else None,
                    'changefreq': changefreq.text if changefreq else None,
                    'priority': priority.text if priority else None
                })

            # Check for sitemap index
            sitemaps = soup.find_all('sitemap')
            is_index = len(sitemaps) > 0

            return {
                'url': sitemap_url,
                'is_index': is_index,
                'url_count': url_count,
                'sitemap_count': len(sitemaps) if is_index else 0,
                'sample_urls': sample_urls,
                'size_bytes': len(response.content)
            }

        except Exception as e:
            return {
                'url': sitemap_url,
                'error': str(e)
            }


def analyze_competitor_keywords(competitor_urls: List[str]) -> Dict[str, Any]:
    """
    Analyze and compare keywords across competitor pages

    Args:
        competitor_urls: List of competitor URLs

    Returns:
        Comparative keyword analysis
    """
    analyzer = KeywordAnalyzer()
    contents = []
    url_data = {}

    for url in competitor_urls:
        try:
            response = requests.get(url, timeout=30)
            soup = BeautifulSoup(response.text, 'html.parser')

            # Remove script and style
            for script in soup(["script", "style"]):
                script.decompose()

            text = soup.get_text(separator=' ', strip=True)
            contents.append(text)

            url_data[url] = {
                'word_count': len(text.split()),
                'title': soup.find('title').string if soup.find('title') else None
            }

        except Exception as e:
            url_data[url] = {'error': str(e)}

    # TF-IDF analysis
    tfidf_df = analyzer.extract_tfidf_keywords(contents, max_features=30)

    return {
        'competitor_urls': url_data,
        'common_keywords': tfidf_df.to_dict('records') if not tfidf_df.empty else [],
        'total_competitors_analyzed': len([u for u in url_data if 'error' not in url_data[u]])
    }
