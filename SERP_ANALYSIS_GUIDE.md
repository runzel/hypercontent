# SERP Analysis Integration Guide

## Overview

ContentSwift has been extended with advanced SERP analysis capabilities using **Spacy** and **SpaceSERP API**. This integration provides:

1. **Entity Extraction** - Extract nouns, adjectives, verbs, and named entities
2. **Heading Scoring** - Score headings for relevance using semantic similarity
3. **Related Search Clustering** - Cluster related searches with semantic analysis
4. **SpaceSERP Integration** - Alternative SERP API provider

## New Features

### 1. Entity Extraction

Extract linguistic features from SERP content including:
- **Nouns** - Most common nouns with frequency counts
- **Adjectives** - Most common adjectives with frequency counts
- **Verbs** - Most common verbs with frequency counts
- **Named Entities** - Organizations, persons, locations, etc.

**Endpoint:** `POST /analyze/entities/{post_id}`

**Example Response:**
```json
{
  "status": "success",
  "data": {
    "top_nouns": [
      {"word": "content", "count": 45},
      {"word": "marketing", "count": 32}
    ],
    "top_adjectives": [
      {"word": "digital", "count": 28},
      {"word": "effective", "count": 21}
    ],
    "top_verbs": [
      {"word": "create", "count": 35},
      {"word": "optimize", "count": 27}
    ],
    "entity_types": {
      "ORG": 12,
      "PERSON": 5,
      "GPE": 8
    }
  }
}
```

### 2. Heading Relevance Scoring

Score headings based on semantic similarity to target keyword.

**Endpoint:** `POST /analyze/headings/{post_id}`

**Example Response:**
```json
{
  "status": "success",
  "data": {
    "keyword": "content marketing",
    "scored_headings": [
      {
        "heading": "Content Marketing Strategy Guide",
        "score": 0.89,
        "relevance": "high"
      },
      {
        "heading": "Social Media Tips",
        "score": 0.42,
        "relevance": "medium"
      }
    ],
    "total_headings": 45
  }
}
```

### 3. Related Search Clustering

Cluster related searches using K-means and TF-IDF vectorization.

**Endpoint:** `POST /analyze/related-searches/{post_id}`

**Example Response:**
```json
{
  "status": "success",
  "data": {
    "clusters": [
      {
        "id": 0,
        "searches": [
          "content marketing strategy",
          "content marketing plan",
          "content marketing tips"
        ],
        "top_terms": ["strategy", "marketing", "content", "plan", "tips"],
        "size": 3
      }
    ],
    "total_searches": 15,
    "n_clusters": 5
  }
}
```

### 4. Full Analysis

Run all analyses at once.

**Endpoint:** `GET /analyze/full/{post_id}`

**Example Response:**
```json
{
  "status": "success",
  "data": {
    "entities": { /* entity analysis results */ },
    "headings": { /* heading scoring results */ },
    "related_searches": { /* clustering results */ }
  }
}
```

### 5. SpaceSERP Search

Alternative SERP API for Google search results.

**Endpoint:** `POST /spaceserp/search`

**Example Request:**
```json
{
  "keyword": "content marketing",
  "hl": "en",
  "gl": "us"
}
```

## Installation & Setup

### 1. Install Dependencies

```bash
cd backend-crt/src
pip install -r requirements.txt
```

### 2. Download Spacy Model

```bash
python -m spacy download en_core_web_sm
```

For other languages:
```bash
python -m spacy download de_core_news_sm  # German
python -m spacy download es_core_news_sm  # Spanish
python -m spacy download fr_core_news_sm  # French
```

### 3. Configure Environment Variables

Add to your `.env` file in `backend-crt/src/`:

```bash
SERPAPI_KEY=your_serpapi_key_here
SPACESERP_API_KEY=your_spaceserp_key_here  # Optional
```

### 4. Update Database Schema

Run the migration to add the new `serp_analysis_result` column:

```bash
cd backend-crt/src
source env/bin/activate
python db/models.py
```

### 5. Restart the Backend

```bash
cd backend-crt
docker-compose down
docker-compose up -d --build
```

## Usage Workflow

### Typical Analysis Flow:

1. **Create a search** using existing `/search/` endpoint
2. **Save links** to analyze using `/links/` endpoint
3. **Scrape content** using `/scrape/{post_id}` endpoint
4. **Run SERP analysis:**
   - Entity extraction: `POST /analyze/entities/{post_id}`
   - Heading scoring: `POST /analyze/headings/{post_id}`
   - Related search clustering: `POST /analyze/related-searches/{post_id}`
   - Or run all at once: `GET /analyze/full/{post_id}`

### Example Using cURL:

```bash
# 1. Create a search
curl -X POST http://localhost:8000/search/ \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "content marketing",
    "searchLang": "en",
    "searchLocation": "us",
    "googleDomain": "google.com"
  }'

# 2. Save links (use post_id from step 1)
curl -X POST http://localhost:8000/links/ \
  -H "Content-Type: application/json" \
  -d '{
    "postId": "1",
    "choosenLinks": ["https://example.com/article1", "https://example.com/article2"]
  }'

# 3. Scrape content
curl http://localhost:8000/scrape/1

# 4. Run full analysis
curl http://localhost:8000/analyze/full/1
```

## Architecture

### New Components:

```
backend-crt/src/
├── serp_analysis.py          # New SERP analysis module
│   ├── SpacySerpAnalyzer     # Entity extraction with Spacy
│   ├── HeadingScorer         # Heading relevance scoring
│   ├── RelatedSearchAnalyzer # Search clustering
│   └── SpaceSerpAPI          # SpaceSERP API client
├── main.py                   # Updated with new endpoints
└── db/
    └── models.py             # Updated with serp_analysis_result field
```

### Technology Stack:

- **Spacy** - NLP and entity extraction
- **Sentence Transformers** - Semantic similarity for heading scoring
- **Scikit-learn** - TF-IDF vectorization and K-means clustering
- **SpaceSERP** - Alternative SERP API

## Performance Considerations

### Lazy Loading

The Spacy model and transformers are loaded on-demand to reduce startup time. The first request may take longer.

### Memory Usage

- Spacy models: ~50MB
- Sentence transformers: ~80MB
- Total additional memory: ~130MB

### Optimization Tips

1. **Use smaller Spacy models** for faster processing:
   - `en_core_web_sm` - Small (12MB)
   - `en_core_web_md` - Medium (40MB)
   - `en_core_web_lg` - Large (560MB)

2. **Cache results** - Analysis results are stored in the database

3. **Batch processing** - Analyze multiple posts in parallel

## API Comparison: SerpAPI vs SpaceSERP

| Feature | SerpAPI | SpaceSERP |
|---------|---------|-----------|
| Free tier | 100 searches/month | Varies |
| Response format | JSON | JSON |
| Coverage | Extensive | Google-focused |
| Speed | Fast | Fast |

## Troubleshooting

### Model Not Found Error

```bash
python -m spacy download en_core_web_sm
```

### Import Errors

```bash
pip install --upgrade -r requirements.txt
```

### Memory Issues

Reduce the Spacy model size or increase Docker memory allocation:

```yaml
# docker-compose.yml
services:
  api:
    mem_limit: 2g
```

## Future Enhancements

- [ ] Multi-language support (automatic language detection)
- [ ] Topic modeling with LDA
- [ ] Sentiment analysis of SERP content
- [ ] Competitive gap analysis
- [ ] Content outline generation
- [ ] Export analysis reports as PDF

## License

This integration maintains the same license as the main ContentSwift project.

## Support

For issues or questions:
- Create an issue on GitHub
- Check existing documentation
- Review API endpoint examples above
