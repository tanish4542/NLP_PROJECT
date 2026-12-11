import MessageList from '@/components/ChatModal/MessageList';
import ChatInput from '@/components/ChatModal/ChatInput';
import ContextPanel from '@/components/ChatModal/ContextPanel';
import { useChat } from '@/lib/hooks/useChat';
import { postChat, postSearch } from '@/lib/api';
import { useNavigate, useLocation, useSearchParams } from 'react-router-dom';
import { useEffect, useRef, useState } from 'react';
import type { SearchResult } from '@/components/Results/ResultsPanel';

interface ChatPageState {
  topicQuery?: string;
  aiAnswer?: string;
  results?: SearchResult[];
}

export default function ChatPage() {
  const nav = useNavigate();
  const location = useLocation();
  const [searchParams] = useSearchParams();
  const state = location.state as ChatPageState | null;
  
  // Get topicQuery from state or query params
  const topicQuery = state?.topicQuery || searchParams.get('q') || undefined;
  const [contextAiAnswer, setContextAiAnswer] = useState<string | undefined>(state?.aiAnswer);
  const [contextResults, setContextResults] = useState<SearchResult[] | undefined>(state?.results);
  const [contextLoading, setContextLoading] = useState(false);
  
  const { messages, send, isStreaming, retryLast } = useChat(topicQuery, contextResults || []);
  const inputRef = useRef<HTMLTextAreaElement | null>(null);
  
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  // Load initial context if topicQuery exists but no state was passed
  useEffect(() => {
    if (topicQuery && !contextAiAnswer && !contextLoading && !state?.aiAnswer) {
      setContextLoading(true);
      
      // Retrieve context first, then ask the chatbot using those documents.
      postSearch(topicQuery, 5, 'combined')
        .catch(() => ({ data: { results: [], ai_answer: undefined } }))
        .then(async (searchRes) => {
          const results = searchRes.data?.results || [];
          setContextResults(results);
          const chatRes = await postChat(topicQuery, results)
            .catch(() => ({ data: { answer: undefined } }));
        const answer = chatRes.data?.answer || searchRes.data?.ai_answer;
        if (answer) {
          setContextAiAnswer(answer);
        }
      }).finally(() => {
        setContextLoading(false);
      });
    } else if (state?.aiAnswer) {
      // State was passed, use it directly
      setContextAiAnswer(state.aiAnswer);
      setContextResults(state.results);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [topicQuery]); // Only run once when topicQuery changes

  return (
    <div className="py-8 md:py-12">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Chat Area */}
        <div className="lg:col-span-2">
          <div className="glass rounded-2xl overflow-hidden flex flex-col h-[calc(100vh-12rem)]">
            <div className="flex items-center justify-between p-4 border-b border-white/10">
              <div className="flex items-center gap-3">
                <div className="h-9 w-9 rounded-full bg-brand-500 grid place-items-center">🤖</div>
                <div>
                  <div className="font-semibold">ChatRank Bot</div>
                  {topicQuery ? (
                    <div className="text-xs text-white/60">Topic: {topicQuery}</div>
                  ) : (
                    <div className="text-xs text-white/60">Ask anything about your query</div>
                  )}
                </div>
              </div>
              <button
                aria-label="Back to home"
                onClick={() => nav('/')}
                className="rounded-lg px-3 py-2 bg-white/5 border border-white/10 hover:bg-white/10"
              >
                ← Home
              </button>
            </div>
            <div className="flex-1 overflow-y-auto px-4 py-3">
              <MessageList messages={messages} isStreaming={isStreaming} onRetry={retryLast} />
            </div>
            <div className="border-t border-white/10 px-4 py-3">
              <ChatInput onSend={send} disabled={isStreaming} />
            </div>
          </div>
        </div>

        {/* Context Panel */}
        <div className="lg:col-span-1">
          <div className="sticky top-8 h-[calc(100vh-12rem)]">
            <ContextPanel
              topicQuery={topicQuery}
              aiAnswer={contextAiAnswer}
              results={contextResults}
              loading={contextLoading}
            />
          </div>
        </div>
      </div>
    </div>
  );
}


