import React, { useEffect, useState } from "react";
import { Send } from "lucide-react";
import { apiClient } from "../api/client";
import { AIConversation } from "../types";

export const AssistantPage: React.FC = () => {
  const [conversations, setConversations] = useState<AIConversation[]>([]);
  const [activeConv, setActiveConv] = useState<AIConversation | null>(null);
  const [topic, setTopic] = useState("Python");
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);

  const loadConversations = async () => {
    const { data } = await apiClient.get<AIConversation[]>("/assistant/conversations");
    setConversations(data);
    if (data.length > 0 && !activeConv) {
      setActiveConv(data[0]);
    }
  };

  useEffect(() => {
    loadConversations();
  }, []);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;
    setSending(true);
    try {
      const { data } = await apiClient.post<AIConversation>("/assistant/chat", {
        message: input,
        topic,
        conversation_id: activeConv?.id ?? null,
      });
      setActiveConv(data);
      setInput("");
      await loadConversations();
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">AI Doubt Assistant</h1>
        <p className="text-sm text-slate-500 mt-1">
          Ask questions about any topic. Uses configured AI provider or local NLP fallback.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 h-[600px]">
        <div className="bg-white rounded-xl border border-slate-200 p-4 flex flex-col">
          <button
            type="button"
            onClick={() => setActiveConv(null)}
            className="w-full py-2 px-3 mb-3 bg-brand-600 hover:bg-brand-700 text-white text-xs font-medium rounded-lg"
          >
            + New Conversation
          </button>
          <div className="flex-1 overflow-y-auto space-y-1.5">
            {conversations.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => setActiveConv(c)}
                className={`w-full text-left px-3 py-2 rounded-lg text-xs truncate ${
                  activeConv?.id === c.id ? "bg-brand-50 text-brand-700 font-medium" : "hover:bg-slate-100 text-slate-700"
                }`}
              >
                {c.title}
              </button>
            ))}
          </div>
        </div>

        <div className="lg:col-span-3 bg-white rounded-xl border border-slate-200 flex flex-col overflow-hidden">
          <div className="p-4 border-b border-slate-200 flex items-center justify-between">
            <span className="text-sm font-semibold text-slate-900">
              {activeConv ? activeConv.title : "New Doubt Session"}
            </span>
            <select
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              className="px-2.5 py-1 border border-slate-300 rounded-lg text-xs bg-white"
            >
              <option value="Python">Python</option>
              <option value="Machine Learning">Machine Learning</option>
              <option value="SQL & Databases">SQL & Databases</option>
              <option value="React & TypeScript">React & TypeScript</option>
              <option value="General">General</option>
            </select>
          </div>

          <div className="flex-1 p-4 overflow-y-auto space-y-4">
            {!activeConv || activeConv.messages.length === 0 ? (
              <div className="text-center text-sm text-slate-400 py-16">
                Ask a question below to start learning with EduGenius AI.
              </div>
            ) : (
              activeConv.messages.map((m) => (
                <div
                  key={m.id}
                  className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}
                >
                  <div
                    className={`max-w-[80%] rounded-xl px-4 py-2.5 text-sm whitespace-pre-wrap ${
                      m.role === "user"
                        ? "bg-brand-600 text-white"
                        : "bg-slate-100 text-slate-800"
                    }`}
                  >
                    <p>{m.content}</p>
                    {m.role === "assistant" && (
                      <p className="text-[10px] text-slate-500 mt-1">Provider: {m.provider}</p>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>

          <form onSubmit={handleSend} className="p-4 border-t border-slate-200 flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask a question (e.g., How does train/test split prevent overfitting?)"
              className="flex-1 px-3 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
            <button
              type="submit"
              disabled={sending || !input.trim()}
              className="px-4 py-2 bg-brand-600 hover:bg-brand-700 disabled:opacity-50 text-white rounded-lg text-sm font-medium inline-flex items-center gap-1.5"
            >
              <Send className="w-4 h-4" /> Send
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
