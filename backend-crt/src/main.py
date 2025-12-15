import os
import requests
# import random
from fastapi import FastAPI
from dotenv import load_dotenv
from serpapi import GoogleSearch
from fastapi.middleware.cors import CORSMiddleware
from concurrent.futures import ThreadPoolExecutor
import asyncio

import newspaper
from bs4 import BeautifulSoup
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.util import bigrams, trigrams

import operator
import nltk

from .db.post import add_post, save_links, get_post, get_all_post, remove_post, update_post
from .serp_analysis import (
    SpacySerpAnalyzer,
    HeadingScorer,
    RelatedSearchAnalyzer,
    SpaceSerpAPI
)
from .seo_toolkit import (
    SEOMetaAnalyzer,
    KeywordAnalyzer,
    ContentSummarizer,
    TechnicalSEOAnalyzer,
    analyze_competitor_keywords
)



# Load env
load_dotenv()
SERPAPI_KEY = os.getenv('SERPAPI_KEY')
SPACESERP_API_KEY = os.getenv('SPACESERP_API_KEY')

# Initialize SERP analyzers
spacy_analyzer = SpacySerpAnalyzer()
heading_scorer = HeadingScorer()
related_search_analyzer = RelatedSearchAnalyzer()
spaceserp_client = SpaceSerpAPI(api_key=SPACESERP_API_KEY)

# Initialize SEO toolkit
seo_meta_analyzer = SEOMetaAnalyzer()
keyword_analyzer = KeywordAnalyzer()
content_summarizer = ContentSummarizer()
technical_seo_analyzer = TechnicalSEOAnalyzer()

app = FastAPI()

# Setup Cors
origins = [
    "http://localhost",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    # allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

nltk.download('punkt')
nltk.download('stopwords')

# API Routes
@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.post('/search/')
def search(search: dict):

    # 1. Get google search API
    googleSearch = GoogleSearch({
        "api_key": SERPAPI_KEY,
        "engine": "google",
        "num": 20,
        "q": search['keyword'], 
        "hl": search['searchLang'],
        "gl": search['searchLocation'],
        "google_domain": search['googleDomain'],
        # "location": location,
    })
    result = googleSearch.get_dict()


    #2. Get google autocomplete API
    autocompleteSearch = GoogleSearch({
        "api_key": SERPAPI_KEY,
        "engine": "google_autocomplete",
        "q": search['keyword']
    })
    autocompleteResult = autocompleteSearch.get_dict()
    result['autocomplete'] = autocompleteResult['suggestions']
    
    post = add_post(
        title = search['keyword'],
        search_query = {
            "q": search['keyword'],
            "hl": search['searchLang'],
            "gl": search['searchLocation'],
            "googleDomain": search['googleDomain'],
        },
        search_result = result
    )

    return {
        "post_id": post.id,
        "search_result": result
    }

@app.post('/links/')
def saveLinks(linkData: dict):
    post = save_links(
        post_id = linkData['postId'],
        choosen_links = linkData['choosenLinks']
    )

    return post

@app.get('/posts')
def getPosts():
    posts = get_all_post()
    return posts

@app.get('/posts/{post_id}')
def getPost(post_id: str):
    post = get_post(post_id)
    return post

@app.put('/posts/{post_id}')
def updatePost(post_id: str, data: dict):
    post = update_post(post_id, data)
    return post

@app.delete('/posts/{post_id}')
def deletePost(post_id: str):
    post = remove_post(post_id)
    return post

@app.get('/scrape/{post_id}')
async def scrape(post_id: str):
    post = get_post(post_id)

    # Return early if exists
    if post.links_scrape_result:
        return {
            "status": "success",
            "data": post.links_scrape_result
        }

    # Scrape links if new
    links = post.choosen_links
    lang = post.search_query['hl']

    contentInfo = []
    allKeywords = []

    with ThreadPoolExecutor() as executor:
        tasks = [asyncio.get_running_loop().run_in_executor(executor, _scrape_article, link, lang) for link in links]
        results = await asyncio.gather(*tasks)

    for result in results:
        if result:
            contentInfo.append(result)
            allKeywords.extend(result['keywords'])

    topKeywords = _getTopKeywords(allKeywords) 
    averageWords = sum([content['totalWords'] for content in contentInfo]) / len(contentInfo)

    links_scrape_result =  {
        "contentInfo": contentInfo,
        "topKeywords": topKeywords,
        "averageWords": averageWords
    }
    update_post(post_id, {
        "links_scrape_result": links_scrape_result
    })

    return {
        "status": "success",
        "data": links_scrape_result
    }

# Currently lang get from hl query parameter
# There's no guarantee it match available language at nltk 
#    https://stackoverflow.com/questions/54573853/nltk-available-languages-for-stopwords

# Newspaper Config
# When using proxy
# config = newspaper.Config()
# config.proxies = {
#     'http': 'http://47.74.226.8:5001' # sample only
# }
# config.request_timeout = 20


def _scrape_article(link, lang):
    # Add config=config in paramter if adding proxy/user_agents
    # article = newspaper.Article(link, keep_article_html=True, config=config)
    article = newspaper.Article(link, keep_article_html=True)
    content = None


    try:
        article.download()
        article.parse()
        content = article.text
        content_html = article.article_html
        content_title = article.title

        # Current logic to detect if it's blocked
        #   is by check if text results is very short
        if len(content) < 100:
            print("Scraping might be blocked! In case expection block not catching up")
            print('---- link ---- \n' + link)
            
            # Scrape from golang endpoint
            endpoint = "http://api-golang:8080/scrape?link=" + link
            response = requests.get(endpoint)

            if response.status_code == 200:
                data = response.json()
                content = data['content']
                content_html = data['content_html']
            else:
                print(f"Error {response.status_code}: {response.text}")

            

        soup = BeautifulSoup(content_html, 'html.parser')
        headings = []

        for heading in soup.find_all(['h1', 'h2', 'h3']):
            headings.append({
                "text": heading.text,
                "tag": heading.name
            })

    except:
        print("-----------")
        print("Error scrape. Todo: run manual fetch ", link)
        print("-----------")
        return None

    if content == None:
        return None
    
    _lang = 'english'
    if lang == 'id':
        _lang = 'indonesian'
    # later add more language, mapping hl query -> nltk language
    # https://stackoverflow.com/questions/54573853/nltk-available-languages-for-stopwords

    text = content.lower()
    word_tokens = word_tokenize(text)
    stop_words = set(stopwords.words(_lang))
    filtered_text = [word for word in word_tokens if word.isalpha() and word not in stop_words]
    
    single_freq_dist = nltk.FreqDist(filtered_text)
    bigram_freq_dist = nltk.FreqDist(bigrams(filtered_text))
    trigram_freq_dist = nltk.FreqDist(trigrams(filtered_text))

    # combine all frequency distribution
    freq_dist = single_freq_dist + bigram_freq_dist + trigram_freq_dist


    keywords = []
    for word, frequency in freq_dist.most_common(10):
        keywords.append({
            "word": word,
            "frequency": frequency
        })

    totalWords = len(content.split())
    return {
        "link": link,
        "totalWords": totalWords,
        "keywords": keywords,
        "title": content_title,
        "headings": headings,
    }

def _getTopKeywords(allKeywords):
    MAX_KEYWORD = 15

    topKeywords = {}
    for word_dict in allKeywords:
        # if word_dict['word'] is tuple, convert it to string
        _word = word_dict['word']
        if isinstance(_word, tuple):
            _word = ' '.join(word_dict['word'])

        word = _word.lower()

        if word in topKeywords:
            topKeywords[word] += word_dict['frequency']
        else:
            topKeywords[word] = word_dict['frequency']

    # sort the dictionary by the frequency in descending order and get the first 10 items
    sorted_topKeywords = sorted(topKeywords.items(), key=operator.itemgetter(1), reverse=True)[:MAX_KEYWORD]
    return sorted_topKeywords


# ========================================
# NEW SERP ANALYSIS ENDPOINTS
# ========================================

@app.post('/analyze/entities/{post_id}')
async def analyze_entities(post_id: str):
    """
    Extract entities (nouns, adjectives, verbs, named entities) from scraped content
    """
    post = get_post(post_id)

    if not post.links_scrape_result:
        return {
            "status": "error",
            "message": "No scraped content available. Please scrape links first."
        }

    # Extract all content texts
    contents = []
    for content_info in post.links_scrape_result.get('contentInfo', []):
        # We'll use title and combine with any available text
        title = content_info.get('title', '')
        if title:
            contents.append(title)

    # Analyze with Spacy
    analysis_result = spacy_analyzer.analyze_multiple_contents(contents)

    # Update post with analysis result
    current_serp_analysis = post.serp_analysis_result or {}
    current_serp_analysis['entities'] = analysis_result

    update_post(post_id, {
        "serp_analysis_result": current_serp_analysis
    })

    return {
        "status": "success",
        "data": analysis_result
    }


@app.post('/analyze/headings/{post_id}')
async def analyze_headings(post_id: str):
    """
    Score headings for relevance using semantic similarity
    """
    post = get_post(post_id)

    if not post.links_scrape_result:
        return {
            "status": "error",
            "message": "No scraped content available. Please scrape links first."
        }

    keyword = post.title
    all_headings = []

    # Extract all headings from scraped content
    for content_info in post.links_scrape_result.get('contentInfo', []):
        headings = content_info.get('headings', [])
        for heading in headings:
            all_headings.append(heading.get('text', ''))

    # Score headings
    scored_headings = heading_scorer.score_headings(keyword, all_headings)

    # Update post with analysis result
    current_serp_analysis = post.serp_analysis_result or {}
    current_serp_analysis['headings'] = {
        "keyword": keyword,
        "scored_headings": scored_headings,
        "total_headings": len(all_headings)
    }

    update_post(post_id, {
        "serp_analysis_result": current_serp_analysis
    })

    return {
        "status": "success",
        "data": current_serp_analysis['headings']
    }


@app.post('/analyze/related-searches/{post_id}')
async def analyze_related_searches(post_id: str):
    """
    Cluster related searches using semantic analysis
    """
    post = get_post(post_id)

    if not post.search_result:
        return {
            "status": "error",
            "message": "No search results available."
        }

    # Extract related searches from SERP result
    related_searches = []

    # Get related searches from SerpAPI result
    if 'related_searches' in post.search_result:
        for item in post.search_result['related_searches']:
            if 'query' in item:
                related_searches.append(item['query'])

    # Get autocomplete suggestions
    if 'autocomplete' in post.search_result:
        for suggestion in post.search_result['autocomplete']:
            if 'value' in suggestion:
                related_searches.append(suggestion['value'])

    if not related_searches:
        return {
            "status": "error",
            "message": "No related searches found in SERP results."
        }

    # Cluster related searches
    cluster_result = related_search_analyzer.cluster_searches(related_searches)

    # Update post with analysis result
    current_serp_analysis = post.serp_analysis_result or {}
    current_serp_analysis['related_searches'] = cluster_result

    update_post(post_id, {
        "serp_analysis_result": current_serp_analysis
    })

    return {
        "status": "success",
        "data": cluster_result
    }


@app.get('/analyze/full/{post_id}')
async def full_analysis(post_id: str):
    """
    Perform full SERP analysis including entities, headings, and related searches
    """
    # Run all analyses
    entities_result = await analyze_entities(post_id)
    headings_result = await analyze_headings(post_id)
    related_result = await analyze_related_searches(post_id)

    # Get updated post
    post = get_post(post_id)

    return {
        "status": "success",
        "data": post.serp_analysis_result
    }


@app.post('/spaceserp/search')
async def spaceserp_search(search_data: dict):
    """
    Search using SpaceSERP API as alternative to SerpAPI

    Example body:
    {
        "keyword": "content marketing",
        "hl": "en",
        "gl": "us"
    }
    """
    keyword = search_data.get('keyword', '')

    if not keyword:
        return {
            "status": "error",
            "message": "Keyword is required"
        }

    # Perform SpaceSERP search
    result = await spaceserp_client.search(
        query=keyword,
        hl=search_data.get('hl', 'en'),
        gl=search_data.get('gl', 'us')
    )

    if 'error' in result:
        return {
            "status": "error",
            "message": result['error']
        }

    return {
        "status": "success",
        "data": result
    }


# ========================================
# SEO TOOLKIT ENDPOINTS
# ========================================

@app.post('/seo/analyze-page')
async def seo_analyze_page(data: dict):
    """
    Comprehensive on-page SEO analysis

    Example body:
    {
        "url": "https://example.com/page"
    }
    """
    url = data.get('url', '')

    if not url:
        return {
            "status": "error",
            "message": "URL is required"
        }

    result = seo_meta_analyzer.analyze_page(url)

    if 'error' in result:
        return {
            "status": "error",
            "message": result['error']
        }

    return {
        "status": "success",
        "data": result
    }


@app.post('/seo/keyword-density')
async def seo_keyword_density(data: dict):
    """
    Analyze keyword density for target keywords

    Example body:
    {
        "text": "Your content text here...",
        "keywords": ["content marketing", "SEO", "digital marketing"]
    }
    """
    text = data.get('text', '')
    keywords = data.get('keywords', [])

    if not text or not keywords:
        return {
            "status": "error",
            "message": "Both text and keywords are required"
        }

    result = keyword_analyzer.analyze_keyword_density(text, keywords)

    return {
        "status": "success",
        "data": result
    }


@app.post('/seo/extract-keywords')
async def seo_extract_keywords(data: dict):
    """
    Extract keywords using TF-IDF analysis

    Example body:
    {
        "documents": ["text 1", "text 2", "text 3"],
        "max_features": 50
    }
    """
    documents = data.get('documents', [])
    max_features = data.get('max_features', 50)

    if not documents:
        return {
            "status": "error",
            "message": "Documents are required"
        }

    df = keyword_analyzer.extract_tfidf_keywords(documents, max_features)

    return {
        "status": "success",
        "data": df.to_dict('records') if not df.empty else []
    }


@app.post('/seo/cluster-keywords')
async def seo_cluster_keywords(data: dict):
    """
    Cluster keywords by semantic similarity

    Example body:
    {
        "keywords": ["keyword 1", "keyword 2", ...],
        "n_clusters": 5
    }
    """
    keywords = data.get('keywords', [])
    n_clusters = data.get('n_clusters', 5)

    if not keywords:
        return {
            "status": "error",
            "message": "Keywords are required"
        }

    result = keyword_analyzer.cluster_keywords(keywords, n_clusters)

    if 'error' in result:
        return {
            "status": "error",
            "message": result['error']
        }

    return {
        "status": "success",
        "data": result
    }


@app.post('/seo/generate-meta-description')
async def seo_generate_meta_description(data: dict):
    """
    Generate SEO-friendly meta description from content

    Example body:
    {
        "text": "Your long content text...",
        "max_length": 155
    }
    """
    text = data.get('text', '')
    max_length = data.get('max_length', 155)

    if not text:
        return {
            "status": "error",
            "message": "Text is required"
        }

    meta_description = content_summarizer.generate_meta_description(text, max_length)

    return {
        "status": "success",
        "data": {
            "meta_description": meta_description,
            "length": len(meta_description),
            "optimal": 120 <= len(meta_description) <= 160
        }
    }


@app.post('/seo/summarize-content')
async def seo_summarize_content(data: dict):
    """
    Summarize content for various purposes

    Example body:
    {
        "text": "Your long content...",
        "sentence_count": 5
    }
    """
    text = data.get('text', '')
    sentence_count = data.get('sentence_count', 5)

    if not text:
        return {
            "status": "error",
            "message": "Text is required"
        }

    summary = content_summarizer.summarize_content(text, sentence_count)

    return {
        "status": "success",
        "data": {
            "summary": summary,
            "original_length": len(text.split()),
            "summary_length": len(summary.split())
        }
    }


@app.get('/seo/robots-txt/{domain:path}')
async def seo_analyze_robots(domain: str):
    """
    Analyze robots.txt file

    Example: /seo/robots-txt/example.com
    """
    result = technical_seo_analyzer.analyze_robots_txt(domain)

    return {
        "status": "success",
        "data": result
    }


@app.post('/seo/analyze-sitemap')
async def seo_analyze_sitemap(data: dict):
    """
    Analyze XML sitemap

    Example body:
    {
        "sitemap_url": "https://example.com/sitemap.xml"
    }
    """
    sitemap_url = data.get('sitemap_url', '')

    if not sitemap_url:
        return {
            "status": "error",
            "message": "Sitemap URL is required"
        }

    result = technical_seo_analyzer.analyze_sitemap(sitemap_url)

    if 'error' in result:
        return {
            "status": "error",
            "message": result['error']
        }

    return {
        "status": "success",
        "data": result
    }


@app.post('/seo/competitor-analysis')
async def seo_competitor_analysis(data: dict):
    """
    Analyze and compare keywords across competitor pages

    Example body:
    {
        "competitor_urls": [
            "https://competitor1.com/page",
            "https://competitor2.com/page"
        ]
    }
    """
    competitor_urls = data.get('competitor_urls', [])

    if not competitor_urls:
        return {
            "status": "error",
            "message": "Competitor URLs are required"
        }

    result = analyze_competitor_keywords(competitor_urls)

    return {
        "status": "success",
        "data": result
    }


@app.post('/seo/extract-ngrams')
async def seo_extract_ngrams(data: dict):
    """
    Extract n-grams from text

    Example body:
    {
        "text": "Your content text...",
        "n": 2,
        "top_n": 20
    }
    """
    text = data.get('text', '')
    n = data.get('n', 2)
    top_n = data.get('top_n', 20)

    if not text:
        return {
            "status": "error",
            "message": "Text is required"
        }

    ngrams = keyword_analyzer.extract_ngrams(text, n, top_n)

    return {
        "status": "success",
        "data": {
            "ngram_type": f"{n}-gram",
            "ngrams": [{"phrase": phrase, "frequency": freq} for phrase, freq in ngrams]
        }
    }


@app.post('/seo/batch-analyze')
async def seo_batch_analyze(data: dict):
    """
    Perform batch SEO analysis on multiple URLs

    Example body:
    {
        "urls": ["https://example.com/page1", "https://example.com/page2"],
        "analyses": ["meta", "technical", "content"]
    }
    """
    urls = data.get('urls', [])
    analyses = data.get('analyses', ['meta', 'technical', 'content'])

    if not urls:
        return {
            "status": "error",
            "message": "URLs are required"
        }

    results = {}

    for url in urls:
        page_result = seo_meta_analyzer.analyze_page(url)
        results[url] = page_result

    return {
        "status": "success",
        "data": {
            "total_urls": len(urls),
            "results": results
        }
    }