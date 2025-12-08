# Keyword Research & Secondary Keyword Analysis Features

This document describes the new keyword research and secondary keyword analysis features integrated into ContentSwift, inspired by ALwrity's SEO capabilities.

## Overview

ContentSwift now includes comprehensive keyword research tools to help you:
- Discover LSI (Latent Semantic Indexing) keywords
- Find co-occurring keywords
- Identify question-based keywords
- Analyze keyword difficulty
- Get related keyword suggestions
- (Optional) Access keyword metrics like search volume and CPC

## Features

### 1. LSI Keywords
**What**: Semantically related terms found in competitor content using TF-IDF analysis.
**Why**: Using LSI keywords helps search engines understand your content better and can improve rankings.
**How**: Automatically extracted from competitor articles, showing relevance scores.

### 2. Co-occurring Keywords
**What**: Terms that frequently appear near your primary keyword in competitor content.
**Why**: These keywords provide context and natural language patterns that improve content quality.
**How**: Analyzes a 50-word window around your primary keyword in all competitor content.

### 3. Question Keywords
**What**: Question-based search queries extracted from Google autocomplete.
**Why**: Answers user questions and captures featured snippet opportunities.
**How**: Automatically categorizes questions by intent (informational, instructional, analytical, etc.).

### 4. Related Keywords
**What**: Keywords from Google's "Related Searches" and "People Also Ask" sections.
**Why**: Expands topical coverage and targets additional search queries.
**How**: Pulled directly from SerpAPI search results.

### 5. Keyword Difficulty Analysis
**What**: Competitive analysis showing how frequently competitors use your target keyword.
**Why**: Helps you understand the optimization level needed to compete.
**How**: Calculates average keyword count, density, and provides an Easy/Medium/Hard rating.

### 6. Keyword Metrics (Optional)
**What**: Search volume, competition level, and CPC data from DataForSEO.
**Why**: Make data-driven decisions about which keywords to target.
**How**: Requires DataForSEO API credentials (see Configuration below).

## How to Use

### In the UI

1. **Search for a keyword** on the home page
2. **Select competitor articles** to analyze
3. **Wait for scraping** to complete (Terms and Outline tabs)
4. **Click the "Keywords" tab** in the sidebar
5. **View comprehensive keyword analysis** including:
   - Primary keyword difficulty rating
   - LSI keywords with relevance scores
   - Co-occurring keywords with frequencies
   - Question-based keywords organized by intent
   - Related keywords from Google

### Via API

#### Get Keyword Research
```bash
GET /keyword-research/{post_id}
```

Returns comprehensive keyword analysis for a post.

**Example Response:**
```json
{
  "status": "success",
  "data": {
    "primary_keyword": "content marketing",
    "lsi_keywords": [
      {
        "keyword": "digital marketing",
        "relevance_score": 0.8234,
        "type": "lsi"
      }
    ],
    "co_occurring_keywords": [
      {
        "keyword": "strategy",
        "frequency": 45,
        "type": "co_occurring"
      }
    ],
    "question_keywords": [
      {
        "keyword": "what is content marketing",
        "type": "question",
        "intent": "informational"
      }
    ],
    "related_keywords": [
      {
        "keyword": "content marketing strategy",
        "type": "related_search"
      }
    ],
    "keyword_difficulty": {
      "keyword": "content marketing",
      "difficulty": "Medium",
      "avg_keyword_count": 5.2,
      "avg_keyword_density": 1.3
    }
  }
}
```

#### Analyze Specific Keywords
```bash
POST /keyword-analyze/
Content-Type: application/json

{
  "keywords": ["content marketing", "SEO", "digital marketing"],
  "location": "United States"
}
```

Gets keyword metrics (requires DataForSEO API credentials).

## Configuration

### Required
- `SERPAPI_KEY` - Already configured for basic Google search features

### Optional (for keyword metrics)
Add to your `.env` file:
```
DATAFORSEO_LOGIN=your_login
DATAFORSEO_PASSWORD=your_password
```

**Note**: Keyword metrics from DataForSEO are optional. All other features work without these credentials.

## Technical Implementation

### Backend
- **Service Module**: `backend-crt/src/services/keyword_research.py`
- **API Endpoints**: Added to `backend-crt/src/main.py`
- **Database**: New `keyword_research` JSON field in Post model
- **Dependencies**: Added `scikit-learn` for TF-IDF analysis

### Frontend
- **Component**: `frontend-crt/src/components/KeywordResearch.tsx`
- **Integration**: New "Keywords" tab in Sidebar component
- **Styling**: Uses existing TailwindCSS theme

### Algorithms Used

1. **TF-IDF (Term Frequency-Inverse Document Frequency)**
   - Identifies semantically important terms
   - Scores keywords by relevance across competitor content

2. **N-gram Analysis**
   - Extracts unigrams, bigrams, and trigrams
   - Captures multi-word keyword phrases

3. **Co-occurrence Analysis**
   - Window-based keyword proximity detection
   - Frequency-weighted relevance scoring

4. **Intent Classification**
   - Categorizes question keywords by user intent
   - Helps prioritize content structure

## Benefits

### For Content Writers
- Discover related topics naturally
- Answer user questions comprehensively
- Write more semantically rich content

### For SEO Specialists
- Understand keyword difficulty before writing
- Target featured snippet opportunities
- Expand topical authority systematically

### For Content Strategists
- Identify content gaps
- Prioritize high-value keywords
- Plan content clusters effectively

## Future Enhancements

Potential improvements for future versions:
- Keyword trend analysis over time
- Competitor keyword gap analysis
- Automated content brief generation
- Keyword clustering and grouping
- Search intent classification
- Seasonal keyword patterns

## Support

For issues or questions about keyword research features:
1. Check that competitor content has been scraped first
2. Verify your SERPAPI_KEY is configured
3. Review the browser console for any API errors
4. Check backend logs for detailed error messages

## Credits

These features were inspired by ALwrity's comprehensive SEO and keyword research capabilities, adapted for ContentSwift's content optimization workflow.
