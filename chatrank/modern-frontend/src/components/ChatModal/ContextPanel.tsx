import { useState } from 'react';
import type { SearchResult } from '@/components/Results/ResultsPanel';
import ResultCard from '@/components/Results/ResultCard';

export default function ContextPanel({
  topicQuery,
  aiAnswer,
  results,
  loading
}: {
  topicQuery?: string;
  aiAnswer?: string;
  results?: SearchResult[];
  loading?: boolean;
}) {
  const [metric, setMetric] = useState<'combined' | 'cosine' | 'tfidf'>('combined');

  if (!topicQuery) {
    return (
      <div className="glass rounded-xl p-6 h-full">
        <div className="text-sm text-white/60 mb-4">Context & Sources</div>
        <div className="text-white/40 text-sm">
          Start by asking something like "Explain machine learning" or search on the home page first.
        </div>
      </div>
    );
  }

  const sorted = results ? [...results].sort((a, b) => {
    const score = (r: SearchResult) =>
      metric === 'combined'
        ? r.combined_score ?? 0
        : metric === 'cosine'
        ? r.cosine_score ?? 0
        : r.tfidf_term_score ?? 0;
    return score(b) - score(a);
  }) : [];

  return (
    <div className="glass rounded-xl p-4 h-full flex flex-col">
      <div className="text-sm text-white/60 mb-4">Context & Sources</div>
      
      {topicQuery && (
        <div className="mb-4">
          <div className="text-xs text-white/50 mb-1">Current Topic</div>
          <div className="font-semibold text-sm">{topicQuery}</div>
        </div>
      )}

      {aiAnswer && (
        <div className="mb-4 pb-4 border-b border-white/10">
          <div className="text-xs text-white/50 mb-2">Summary</div>
          <div className="text-sm text-white/80 line-clamp-4">{aiAnswer}</div>
        </div>
      )}

      {results && results.length > 0 && (
        <div className="flex-1 overflow-hidden flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <div className="text-xs text-white/50">Ranked Sources</div>
            <div className="flex gap-1">
              {(['combined', 'cosine', 'tfidf'] as const).map((m) => (
                <button
                  key={m}
                  onClick={() => setMetric(m)}
                  className={`text-[10px] rounded-full px-2 py-0.5 border ${
                    metric === m
                      ? 'bg-brand-500 text-white border-brand-500'
                      : 'bg-white/5 border-white/10'
                  }`}
                >
                  {m.toUpperCase()}
                </button>
              ))}
            </div>
          </div>
          <div className="flex-1 overflow-y-auto space-y-2 pr-1">
            {sorted.map((r, i) => (
              <div key={`${r.url}-${i}`}>
                <ResultCard index={i} result={r} metric={metric} />
              </div>
            ))}
          </div>
        </div>
      )}

      {loading && (
        <div className="space-y-2">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="h-16 rounded-lg bg-white/5 border border-white/10 animate-pulse" />
          ))}
        </div>
      )}

      {!loading && !results && topicQuery && (
        <div className="text-white/40 text-xs">No sources available yet.</div>
      )}
    </div>
  );
}

