"use client"
import { useEffect, useState } from "react";

interface KeywordData {
    keyword: string;
    relevance_score?: number;
    frequency?: number;
    type: string;
    intent?: string;
    snippet?: string;
}

interface KeywordDifficulty {
    keyword: string;
    difficulty: string;
    avg_keyword_count: number;
    avg_keyword_density: number;
}

interface KeywordResearchData {
    primary_keyword: string;
    lsi_keywords: KeywordData[];
    co_occurring_keywords: KeywordData[];
    question_keywords: KeywordData[];
    related_keywords: KeywordData[];
    keyword_difficulty: KeywordDifficulty;
}

export default function KeywordResearch({ id }: { id: string }) {
    const [data, setData] = useState<KeywordResearchData | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const fetchKeywordResearch = async () => {
            try {
                const res = await fetch(`http://localhost:8000/keyword-research/${id}`);

                if (!res.ok) {
                    const errorData = await res.json();
                    throw new Error(errorData.message || 'Failed to fetch keyword research');
                }

                const responseData = await res.json();
                setData(responseData.data);
                setLoading(false);
            } catch (err: any) {
                console.error(err);
                setError(err.message);
                setLoading(false);
            }
        };

        fetchKeywordResearch();
    }, [id]);

    if (loading) {
        return (
            <div className="p-4">
                <p>Analyzing keywords... (This may take a moment)</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="p-4 text-red-600">
                <p>Error: {error}</p>
                <p className="text-sm mt-2">Make sure you've scraped competitor content first.</p>
            </div>
        );
    }

    if (!data) {
        return (
            <div className="p-4">
                <p>No keyword research data available.</p>
            </div>
        );
    }

    return (
        <div className="text-sm">
            {/* Primary Keyword Info */}
            <section className="my-4">
                <h3 className="text-lg font-bold text-emerald-700">Primary Keyword</h3>
                <p className="text-base font-semibold mt-1">{data.primary_keyword}</p>
            </section>

            {/* Keyword Difficulty */}
            {data.keyword_difficulty && Object.keys(data.keyword_difficulty).length > 0 && (
                <section className="my-4 p-3 bg-white rounded">
                    <h3 className="font-bold text-emerald-700 mb-2">Keyword Difficulty</h3>
                    <div className="space-y-1">
                        <p>
                            <span className="font-semibold">Difficulty: </span>
                            <span className={`
                                ${data.keyword_difficulty.difficulty === 'Easy' ? 'text-green-600' : ''}
                                ${data.keyword_difficulty.difficulty === 'Medium' ? 'text-yellow-600' : ''}
                                ${data.keyword_difficulty.difficulty === 'Hard' ? 'text-red-600' : ''}
                                font-bold
                            `}>
                                {data.keyword_difficulty.difficulty}
                            </span>
                        </p>
                        <p>
                            <span className="font-semibold">Avg. Usage: </span>
                            {data.keyword_difficulty.avg_keyword_count} times per article
                        </p>
                        <p>
                            <span className="font-semibold">Avg. Density: </span>
                            {data.keyword_difficulty.avg_keyword_density}%
                        </p>
                    </div>
                </section>
            )}

            {/* LSI Keywords */}
            {data.lsi_keywords && data.lsi_keywords.length > 0 && (
                <section className="my-4">
                    <h3 className="font-bold text-emerald-700 mb-2">LSI Keywords</h3>
                    <p className="text-xs italic mb-2">Semantically related terms found in competitor content</p>
                    <div className="space-y-2">
                        {data.lsi_keywords.slice(0, 15).map((item, index) => (
                            <div key={index} className="flex justify-between items-center p-2 bg-white rounded">
                                <span className="font-medium">{item.keyword}</span>
                                <span className="text-xs bg-emerald-100 px-2 py-1 rounded">
                                    {(item.relevance_score! * 100).toFixed(1)}% relevant
                                </span>
                            </div>
                        ))}
                    </div>
                </section>
            )}

            {/* Co-occurring Keywords */}
            {data.co_occurring_keywords && data.co_occurring_keywords.length > 0 && (
                <section className="my-4">
                    <h3 className="font-bold text-emerald-700 mb-2">Co-occurring Keywords</h3>
                    <p className="text-xs italic mb-2">Terms frequently appearing near the primary keyword</p>
                    <div className="space-y-2">
                        {data.co_occurring_keywords.slice(0, 10).map((item, index) => (
                            <div key={index} className="flex justify-between items-center p-2 bg-white rounded">
                                <span className="font-medium">{item.keyword}</span>
                                <span className="text-xs bg-blue-100 px-2 py-1 rounded">
                                    {item.frequency} times
                                </span>
                            </div>
                        ))}
                    </div>
                </section>
            )}

            {/* Question Keywords */}
            {data.question_keywords && data.question_keywords.length > 0 && (
                <section className="my-4">
                    <h3 className="font-bold text-emerald-700 mb-2">Question Keywords</h3>
                    <p className="text-xs italic mb-2">Question-based search queries to address</p>
                    <div className="space-y-2">
                        {data.question_keywords.map((item, index) => (
                            <div key={index} className="p-2 bg-white rounded">
                                <p className="font-medium">{item.keyword}</p>
                                {item.intent && (
                                    <span className="text-xs text-gray-600 italic">
                                        Intent: {item.intent}
                                    </span>
                                )}
                            </div>
                        ))}
                    </div>
                </section>
            )}

            {/* Related Keywords */}
            {data.related_keywords && data.related_keywords.length > 0 && (
                <section className="my-4">
                    <h3 className="font-bold text-emerald-700 mb-2">Related Keywords</h3>
                    <p className="text-xs italic mb-2">From Google related searches and "People also ask"</p>
                    <div className="space-y-2">
                        {data.related_keywords.map((item, index) => (
                            <div key={index} className="p-2 bg-white rounded">
                                <p className="font-medium">{item.keyword}</p>
                                {item.snippet && (
                                    <p className="text-xs text-gray-600 mt-1 italic">
                                        {item.snippet}
                                    </p>
                                )}
                                <span className="text-xs text-emerald-600">
                                    {item.type === 'people_also_ask' ? 'People also ask' : 'Related search'}
                                </span>
                            </div>
                        ))}
                    </div>
                </section>
            )}
        </div>
    );
}
