"""
Example Usage Script for SERP Analysis Features

This script demonstrates how to use the new SERP analysis features
including entity extraction, heading scoring, and related search clustering.
"""

import asyncio
from serp_analysis import (
    SpacySerpAnalyzer,
    HeadingScorer,
    RelatedSearchAnalyzer,
    SpaceSerpAPI
)


async def example_entity_extraction():
    """Example: Extract entities from content"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Entity Extraction")
    print("="*60)

    analyzer = SpacySerpAnalyzer()

    sample_text = """
    Content marketing is a strategic marketing approach focused on creating
    and distributing valuable, relevant content to attract and retain a
    clearly defined audience. Companies like HubSpot and Moz have successfully
    implemented content marketing strategies to drive organic traffic.
    """

    result = analyzer.extract_entities(sample_text)

    print("\nTop Nouns:")
    for item in result['nouns'][:5]:
        print(f"  - {item['word']}: {item['count']}")

    print("\nTop Adjectives:")
    for item in result['adjectives'][:5]:
        print(f"  - {item['word']}: {item['count']}")

    print("\nTop Verbs:")
    for item in result['verbs'][:5]:
        print(f"  - {item['word']}: {item['count']}")

    print("\nNamed Entities:")
    for entity in result['entities']:
        print(f"  - {entity['text']} ({entity['label']})")


async def example_heading_scoring():
    """Example: Score headings for relevance"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Heading Scoring")
    print("="*60)

    scorer = HeadingScorer()

    keyword = "content marketing"
    headings = [
        "The Ultimate Content Marketing Guide 2024",
        "10 Content Marketing Strategies That Work",
        "How to Improve Your SEO Rankings",
        "Social Media Best Practices",
        "Email Marketing Tips for Beginners",
        "Content Marketing ROI: A Complete Guide"
    ]

    scored = scorer.score_headings(keyword, headings)

    print(f"\nKeyword: {keyword}")
    print("\nScored Headings (sorted by relevance):")
    for item in scored:
        print(f"  [{item['relevance'].upper()}] {item['score']:.3f} - {item['heading']}")


async def example_related_search_clustering():
    """Example: Cluster related searches"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Related Search Clustering")
    print("="*60)

    analyzer = RelatedSearchAnalyzer()

    related_searches = [
        "content marketing strategy",
        "content marketing tips",
        "content marketing examples",
        "content marketing plan",
        "social media marketing",
        "social media strategy",
        "email marketing campaigns",
        "email marketing best practices",
        "seo optimization techniques",
        "seo keywords research",
        "digital marketing guide",
        "online marketing strategies"
    ]

    result = analyzer.cluster_searches(related_searches, n_clusters=3)

    print(f"\nTotal Searches: {result['total_searches']}")
    print(f"Number of Clusters: {result['n_clusters']}")

    for cluster in result['clusters']:
        print(f"\n--- Cluster {cluster['id']} ({cluster['size']} searches) ---")
        print(f"Top Terms: {', '.join(cluster['top_terms'])}")
        print("Searches:")
        for search in cluster['searches']:
            print(f"  - {search}")


async def example_combined_analysis():
    """Example: Combined analysis workflow"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Combined Analysis Workflow")
    print("="*60)

    # Sample SERP data
    keyword = "content marketing"

    contents = [
        """
        Content marketing is essential for modern businesses. Creating valuable
        content helps attract customers and build brand authority. Successful
        content marketing requires a strategic approach and consistent execution.
        """,
        """
        Digital marketing strategies include content creation, SEO optimization,
        and social media engagement. Companies must focus on creating high-quality
        content that resonates with their target audience.
        """
    ]

    headings = [
        "What is Content Marketing?",
        "Content Marketing Strategy Guide",
        "SEO Best Practices",
        "How to Create Engaging Content"
    ]

    related_searches = [
        "content marketing strategy",
        "content marketing examples",
        "content marketing tips"
    ]

    # 1. Entity Analysis
    print("\n1. Analyzing Entities...")
    entity_analyzer = SpacySerpAnalyzer()
    entity_result = entity_analyzer.analyze_multiple_contents(contents)
    print(f"   Found {entity_result['total_entities']} entities")
    print(f"   Top noun: {entity_result['top_nouns'][0]['word']}")

    # 2. Heading Scoring
    print("\n2. Scoring Headings...")
    heading_scorer = HeadingScorer()
    scored_headings = heading_scorer.score_headings(keyword, headings)
    print(f"   Best heading: {scored_headings[0]['heading']}")
    print(f"   Relevance score: {scored_headings[0]['score']:.3f}")

    # 3. Search Clustering
    print("\n3. Clustering Related Searches...")
    search_analyzer = RelatedSearchAnalyzer()
    cluster_result = search_analyzer.cluster_searches(related_searches)
    print(f"   Created {cluster_result['n_clusters']} clusters")

    print("\n✅ Analysis complete!")


async def main():
    """Run all examples"""
    print("\n" + "="*60)
    print("SERP ANALYSIS - EXAMPLE USAGE")
    print("="*60)

    try:
        await example_entity_extraction()
        await example_heading_scoring()
        await example_related_search_clustering()
        await example_combined_analysis()

        print("\n" + "="*60)
        print("All examples completed successfully! ✨")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you have installed all dependencies:")
        print("  pip install -r requirements.txt")
        print("  python -m spacy download en_core_web_sm")


if __name__ == "__main__":
    asyncio.run(main())
