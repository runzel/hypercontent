"""
SEO Toolkit - Example Usage Scripts

This script demonstrates how to use the SEO Toolkit for various SEO tasks.
"""

import asyncio
import sys
from seo_toolkit import (
    SEOMetaAnalyzer,
    KeywordAnalyzer,
    ContentSummarizer,
    TechnicalSEOAnalyzer,
    analyze_competitor_keywords
)


def print_section(title: str):
    """Print formatted section header"""
    print("\n" + "="*70)
    print(f" {title}")
    print("="*70 + "\n")


async def example_page_analysis():
    """Example: Comprehensive on-page SEO analysis"""
    print_section("EXAMPLE 1: On-Page SEO Analysis")

    analyzer = SEOMetaAnalyzer()

    # Analyze a sample page
    url = "https://www.wikipedia.org"
    print(f"Analyzing: {url}\n")

    result = analyzer.analyze_page(url)

    if 'error' in result:
        print(f"❌ Error: {result['error']}")
        return

    # Display key metrics
    print("📊 Key Metrics:")
    print(f"  Status Code: {result['status_code']}")
    print(f"  Response Time: {result['technical_seo']['response_time_ms']}ms")
    print(f"  HTTPS: {'✅' if result['technical_seo']['has_https'] else '❌'}")

    print("\n📄 Meta Tags:")
    meta = result['meta_tags']
    print(f"  Title: {meta['title']['content'][:50]}...")
    print(f"  Title Length: {meta['title']['length']} chars ({'✅ Optimal' if meta['title']['optimal'] else '⚠️ Not optimal'})")

    if meta['description']['content']:
        print(f"  Description: {meta['description']['content'][:50]}...")
        print(f"  Description Length: {meta['description']['length']} chars ({'✅ Optimal' if meta['description']['optimal'] else '⚠️ Not optimal'})")

    print("\n🔤 Headings:")
    headings = result['headings']
    print(f"  H1 Count: {headings['h1_count']} ({'✅ Optimal' if headings['h1_optimal'] else '⚠️ Multiple H1s'})")
    print(f"  Total Headings: {headings['total_headings']}")

    if headings['headings']['h1']:
        print(f"  First H1: {headings['headings']['h1'][0]['text'][:60]}...")

    print("\n📝 Content:")
    content = result['content_stats']
    print(f"  Word Count: {content['word_count']}")
    print(f"  Sentences: {content['sentence_count']}")
    print(f"  Readability: {content['readability_grade']}")
    print(f"  Flesch Score: {content['readability']['flesch_reading_ease']:.1f}")

    print("\n🔗 Links:")
    links = result['links']
    print(f"  Total Links: {links['total_links']}")
    print(f"  Internal: {links['internal_links']}")
    print(f"  External: {links['external_links']}")
    print(f"  Nofollow: {links['nofollow_count']}")

    print("\n🖼️ Images:")
    images = result['images']
    print(f"  Total Images: {images['total_images']}")
    print(f"  Missing Alt: {images['missing_alt']}")
    print(f"  Alt Coverage: {images['alt_coverage']:.1f}%")


async def example_keyword_density():
    """Example: Keyword density analysis"""
    print_section("EXAMPLE 2: Keyword Density Analysis")

    analyzer = KeywordAnalyzer()

    sample_text = """
    Content marketing is a strategic marketing approach focused on creating
    and distributing valuable, relevant, and consistent content to attract
    and retain a clearly defined audience. The goal of content marketing is
    to drive profitable customer action. Content marketing helps businesses
    build trust and relationships with their target audience through valuable
    content. Effective content marketing requires a well-planned content strategy
    that aligns with business objectives and audience needs.
    """

    keywords = ["content marketing", "content strategy", "audience", "valuable content"]

    print(f"Analyzing text ({len(sample_text.split())} words) for keywords:\n")
    for kw in keywords:
        print(f"  • {kw}")

    result = analyzer.analyze_keyword_density(sample_text, keywords)

    print(f"\n📊 Results:\n")
    for keyword, data in result['keyword_densities'].items():
        status = "✅" if data['optimal'] else "⚠️"
        print(f"{status} {keyword}:")
        print(f"   Count: {data['count']}")
        print(f"   Density: {data['density_percent']}%")
        print(f"   Recommendation: {data['recommendation']}\n")


async def example_tfidf_extraction():
    """Example: TF-IDF keyword extraction"""
    print_section("EXAMPLE 3: TF-IDF Keyword Extraction")

    analyzer = KeywordAnalyzer()

    documents = [
        """
        Search engine optimization (SEO) is the process of improving the quality
        and quantity of website traffic through organic search engine results.
        """,
        """
        SEO targets unpaid traffic rather than direct traffic or paid traffic.
        Successful SEO requires understanding search engine algorithms.
        """,
        """
        Content optimization is a key component of SEO strategy. Quality content
        helps improve search rankings and user engagement.
        """
    ]

    print(f"Extracting keywords from {len(documents)} documents...\n")

    df = analyzer.extract_tfidf_keywords(documents, max_features=15)

    print("🎯 Top Keywords by TF-IDF Score:\n")
    for idx, row in df.head(10).iterrows():
        print(f"  {idx+1}. {row['keyword']:<25} Score: {row['tfidf_score']:.4f}")


async def example_keyword_clustering():
    """Example: Keyword clustering"""
    print_section("EXAMPLE 4: Keyword Clustering")

    analyzer = KeywordAnalyzer()

    keywords = [
        "content marketing strategy",
        "content marketing plan",
        "content marketing tips",
        "SEO optimization",
        "SEO ranking factors",
        "SEO best practices",
        "social media marketing",
        "social media strategy",
        "social media engagement",
        "email marketing campaigns",
        "email marketing automation",
        "email marketing best practices"
    ]

    print(f"Clustering {len(keywords)} keywords into semantic groups...\n")

    result = analyzer.cluster_keywords(keywords, n_clusters=4)

    print(f"📦 {result['n_clusters']} Clusters Created:\n")

    for cluster in result['clusters']:
        print(f"Cluster {cluster['id']} ({cluster['size']} keywords):")
        for kw in cluster['keywords']:
            print(f"  • {kw}")
        print()


async def example_meta_description_generator():
    """Example: Meta description generation"""
    print_section("EXAMPLE 5: Auto-Generate Meta Description")

    summarizer = ContentSummarizer()

    article_text = """
    Content marketing has become an essential strategy for businesses looking to
    build brand awareness and engage with their target audience. Unlike traditional
    advertising, content marketing focuses on creating valuable, relevant content
    that attracts and retains customers. This approach helps businesses establish
    thought leadership, build trust, and drive organic traffic to their websites.

    Successful content marketing requires a well-defined strategy that aligns with
    business goals and audience needs. This includes understanding your target
    audience, creating high-quality content, and distributing it through the right
    channels. Content can take many forms, including blog posts, videos, infographics,
    podcasts, and social media updates.

    The key to effective content marketing is consistency and value. By regularly
    publishing helpful, informative content, businesses can position themselves as
    industry experts and build lasting relationships with their audience.
    """

    print("Original article excerpt:")
    print(f"{article_text[:200]}...\n")
    print(f"Article length: {len(article_text.split())} words\n")

    meta_desc = summarizer.generate_meta_description(article_text, max_length=155)

    print("✍️ Generated Meta Description:")
    print(f"\"{meta_desc}\"")
    print(f"\nLength: {len(meta_desc)} characters")
    print(f"Optimal: {'✅ Yes' if 120 <= len(meta_desc) <= 160 else '⚠️ No'}")


async def example_ngram_extraction():
    """Example: N-gram extraction"""
    print_section("EXAMPLE 6: N-gram Extraction")

    analyzer = KeywordAnalyzer()

    text = """
    Digital marketing strategies include search engine optimization, content marketing,
    social media marketing, email marketing, and paid advertising. Effective digital
    marketing requires understanding your target audience and creating valuable content
    that resonates with them. Content marketing is particularly important for building
    brand awareness and establishing thought leadership in your industry.
    """

    print("Extracting bi-grams (2-word phrases)...\n")

    bigrams = analyzer.extract_ngrams(text, n=2, top_n=10)

    print("🔤 Top Bi-grams:\n")
    for phrase, freq in bigrams:
        print(f"  {phrase:<30} {freq} occurrences")

    print("\n\nExtracting tri-grams (3-word phrases)...\n")

    trigrams = analyzer.extract_ngrams(text, n=3, top_n=5)

    print("🔤 Top Tri-grams:\n")
    for phrase, freq in trigrams:
        print(f"  {phrase:<40} {freq} occurrences")


async def example_robots_analysis():
    """Example: Robots.txt analysis"""
    print_section("EXAMPLE 7: Robots.txt Analysis")

    analyzer = TechnicalSEOAnalyzer()

    domain = "wikipedia.org"
    print(f"Analyzing robots.txt for: {domain}\n")

    result = analyzer.analyze_robots_txt(domain)

    if result.get('exists'):
        print("✅ robots.txt found!\n")
        print(f"📍 URL: {result['url']}")
        print(f"📦 Size: {result['size_bytes']} bytes")

        if result.get('sitemaps'):
            print(f"\n🗺️ Sitemaps ({len(result['sitemaps'])}):")
            for sitemap in result['sitemaps']:
                print(f"  • {sitemap}")

        if result.get('user_agents'):
            print(f"\n🤖 User Agents ({len(result['user_agents'])}):")
            for ua in result['user_agents'][:5]:
                print(f"  • {ua}")

        if result.get('disallow_rules'):
            print(f"\n🚫 Disallow Rules ({len(result['disallow_rules'])}):")
            for rule in result['disallow_rules'][:5]:
                print(f"  • {rule}")
    else:
        print(f"❌ robots.txt not found")
        if 'error' in result:
            print(f"Error: {result['error']}")


async def example_competitor_analysis():
    """Example: Competitor keyword analysis"""
    print_section("EXAMPLE 8: Competitor Keyword Analysis")

    # Note: This is a demonstration - replace with actual competitor URLs
    competitor_urls = [
        "https://www.example.com",
        "https://www.wikipedia.org"
    ]

    print("Analyzing competitor pages:\n")
    for url in competitor_urls:
        print(f"  • {url}")

    print("\n🔄 Fetching and analyzing content...\n")

    try:
        result = analyze_competitor_keywords(competitor_urls)

        print("📊 Analysis Results:\n")
        print(f"Competitors analyzed: {result['total_competitors_analyzed']}")

        if result.get('common_keywords'):
            print(f"\n🎯 Top Common Keywords:\n")
            for kw in result['common_keywords'][:10]:
                print(f"  {kw['keyword']:<30} TF-IDF: {kw['tfidf_score']:.4f}")

    except Exception as e:
        print(f"❌ Error: {e}")


async def main():
    """Run all examples"""
    print("\n" + "="*70)
    print(" SEO TOOLKIT - COMPREHENSIVE EXAMPLES")
    print("="*70)

    examples = [
        ("Page Analysis", example_page_analysis),
        ("Keyword Density", example_keyword_density),
        ("TF-IDF Extraction", example_tfidf_extraction),
        ("Keyword Clustering", example_keyword_clustering),
        ("Meta Description", example_meta_description_generator),
        ("N-gram Extraction", example_ngram_extraction),
        ("Robots.txt", example_robots_analysis),
        ("Competitor Analysis", example_competitor_analysis)
    ]

    for i, (name, func) in enumerate(examples, 1):
        try:
            await func()
        except KeyboardInterrupt:
            print("\n\n⏸️ Interrupted by user")
            break
        except Exception as e:
            print(f"\n❌ Error in {name}: {str(e)}\n")
            continue

        if i < len(examples):
            input("\nPress Enter to continue to next example...")

    print("\n" + "="*70)
    print(" ✅ All examples completed!")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)
