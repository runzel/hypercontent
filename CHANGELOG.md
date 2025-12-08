# Changelog

## [Unreleased] - 2024-12-08

### Added - SERP Analysis Integration

#### New Features
- **Spacy Integration** for advanced NLP analysis
- **Entity Extraction** - Extract nouns, adjectives, verbs, and named entities from SERP content
- **Heading Scoring** - Score headings for relevance using semantic similarity with Sentence Transformers
- **Related Search Clustering** - Cluster related searches using K-means and TF-IDF vectorization
- **SpaceSERP API Integration** - Alternative SERP API provider to SerpAPI

#### New API Endpoints
- `POST /analyze/entities/{post_id}` - Extract linguistic features from scraped content
- `POST /analyze/headings/{post_id}` - Score headings for keyword relevance
- `POST /analyze/related-searches/{post_id}` - Cluster related searches semantically
- `GET /analyze/full/{post_id}` - Run complete SERP analysis
- `POST /spaceserp/search` - Search using SpaceSERP API

#### New Files
- `backend-crt/src/serp_analysis.py` - SERP analysis module with Spacy integration
- `backend-crt/src/example_usage.py` - Example usage script
- `backend-crt/src/.env.example` - Environment variables template
- `SERP_ANALYSIS_GUIDE.md` - Comprehensive documentation
- `setup_serp_analysis.sh` - Automated setup script

#### Database Changes
- Added `serp_analysis_result` JSON column to `Post` model

#### Dependencies Added
- spacy==3.7.2
- transformers==4.36.0
- torch==2.1.0
- scikit-learn==1.3.2
- pandas==2.1.4
- matplotlib==3.8.2
- wordcloud==1.9.3
- httpx==0.25.2
- sentence-transformers==2.2.2

#### Technical Details

**Entity Extraction Features:**
- Part-of-speech tagging (nouns, adjectives, verbs)
- Named entity recognition (persons, organizations, locations)
- Frequency analysis of linguistic features
- Multi-content aggregation

**Heading Scoring:**
- Semantic similarity using Sentence Transformers
- Cosine similarity scoring
- Relevance categorization (high/medium/low)
- Fallback to keyword matching

**Search Clustering:**
- TF-IDF vectorization
- K-means clustering
- Automatic cluster size optimization
- Top term extraction per cluster

**SpaceSERP Integration:**
- Async and sync API clients
- Configurable search parameters
- Full Google SERP data support

### Installation

1. Install dependencies:
```bash
cd backend-crt/src
pip install -r requirements.txt
```

2. Download Spacy model:
```bash
python -m spacy download en_core_web_sm
```

3. Or use automated setup:
```bash
./setup_serp_analysis.sh
```

### Usage Example

```python
# Entity Extraction
POST /analyze/entities/1

# Heading Scoring
POST /analyze/headings/1

# Related Search Clustering
POST /analyze/related-searches/1

# Full Analysis
GET /analyze/full/1
```

For detailed usage instructions, see `SERP_ANALYSIS_GUIDE.md`.

---

## Previous Versions

See git history for previous changes.
