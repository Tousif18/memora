
import { useCallback, useEffect, useRef, useState } from "react";
import {
  Bot,
  Loader2,
  MessageCircle,
  Plus,
  Send,
  Trash2,
} from "lucide-react";

import {
  createConversation,
  deleteConversation,
  getConversation,
  getConversations,
  sendChatMessage,
  type Conversation,
  type ConversationDetail,
  type ChatMessage,
} from "../lib/api";

function formatMessageTime(value: string): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "";
  }

  return date.toLocaleTimeString([], {
    hour: "numeric",
    minute: "2-digit",
  });
}

export default function ChatPanel() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversation, setActiveConversation] =
    useState<ConversationDetail | null>(null);

  const [message, setMessage] = useState("");
  const [loadingList, setLoadingList] = useState(true);
  const [loadingConversation, setLoadingConversation] = useState(false);
  const [sending, setSending] = useState(false);
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState("");

  const messagesEndRef = useRef<HTMLDivElement>(null);

  const loadConversations = useCallback(async () => {
    setLoadingList(true);
    setError("");

    try {
      const items = await getConversations();
      setConversations(items);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load your conversations.",
      );
    } finally {
      setLoadingList(false);
    }
  }, []);

  useEffect(() => {
    void loadConversations();
  }, [loadConversations]);

  useEffect(() => {
  const element = messagesEndRef.current;

  if (element && typeof element.scrollIntoView === "function") {
    element.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }
}, [activeConversation?.messages.length, sending]);
  async function openConversation(id: string) {
    setLoadingConversation(true);
    setError("");

    try {
      const detail = await getConversation(id);
      setActiveConversation(detail);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to open this conversation.",
      );
    } finally {
      setLoadingConversation(false);
    }
  }

  async function handleNewConversation() {
    setCreating(true);
    setError("");

    try {
      const conversation = await createConversation();
      setConversations((previous) => [conversation, ...previous]);
      setActiveConversation({
        ...conversation,
        messages: [],
      });
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to start a conversation.",
      );
    } finally {
      setCreating(false);
    }
  }

  async function handleSendMessage(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const content = message.trim();

    if (!content || !activeConversation || sending) {
      return;
    }

    setSending(true);
    setError("");
    setMessage("");

    try {
      const exchange = await sendChatMessage(
        activeConversation.id,
        content,
      );

      setActiveConversation((previous) => {
        if (!previous || previous.id !== activeConversation.id) {
          return previous;
        }

        return {
          ...previous,
          messages: [
            ...previous.messages,
            exchange.user_message,
            exchange.assistant_message,
          ],
          message_count: previous.message_count + 2,
          updated_at: exchange.assistant_message.created_at,
        };
      });

      await loadConversations();
    } catch (err) {
      setMessage(content);
      setError(
        err instanceof Error
          ? err.message
          : "Unable to send your message. Please try again.",
      );
    } finally {
      setSending(false);
    }
  }

  async function handleDeleteConversation(id: string) {
    const confirmed = window.confirm(
      "Delete this conversation and its messages permanently?",
    );

    if (!confirmed) {
      return;
    }

    setError("");

    try {
      await deleteConversation(id);

      setConversations((previous) =>
        previous.filter((item) => item.id !== id),
      );

      if (activeConversation?.id === id) {
        setActiveConversation(null);
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to delete this conversation.",
      );
    }
  }

  const messages: ChatMessage[] = activeConversation?.messages ?? [];

  return (
    <section className="overflow-hidden rounded-3xl border border-memora-line bg-white shadow-soft">
      <div className="grid min-h-[620px] md:grid-cols-[240px_minmax(0,1fr)]">
        {/* Conversation sidebar */}
        <aside className="border-b border-memora-line bg-memora-canvas/60 p-4 md:border-b-0 md:border-r">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-semibold">Your conversations</h2>

            <button
              type="button"
              onClick={handleNewConversation}
              disabled={creating}
              aria-label="Start a new conversation"
              className="rounded-xl bg-memora-green p-2 text-white transition hover:opacity-90 disabled:opacity-50"
            >
              {creating ? (
                <Loader2 size={17} className="animate-spin" />
              ) : (
                <Plus size={17} />
              )}
            </button>
          </div>

          <button
            type="button"
            onClick={handleNewConversation}
            disabled={creating}
            className="mb-4 flex w-full items-center justify-center gap-2 rounded-xl border border-memora-line bg-white px-3 py-2.5 text-sm font-medium text-memora-green transition hover:bg-memora-pale disabled:opacity-50"
          >
            <Plus size={16} />
            New conversation
          </button>

          {loadingList ? (
            <div className="flex items-center gap-2 py-4 text-xs text-memora-muted">
              <Loader2 size={15} className="animate-spin" />
              Loading conversations...
            </div>
          ) : conversations.length === 0 ? (
            <p className="py-4 text-xs leading-5 text-memora-muted">
              Your conversations will appear here.
            </p>
          ) : (
            <div className="flex max-h-[360px] flex-col gap-2 overflow-y-auto">
              {conversations.map((conversation) => (
                <div
                  key={conversation.id}
                  className={`group flex items-start gap-1 rounded-xl border p-2 ${
                    activeConversation?.id === conversation.id
                      ? "border-memora-green/30 bg-memora-pale"
                      : "border-transparent hover:bg-white"
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => openConversation(conversation.id)}
                    className="min-w-0 flex-1 text-left"
                  >
                    <span className="block truncate text-xs font-medium text-memora-ink">
                      {conversation.title}
                    </span>
                    <span className="mt-1 block text-[10px] text-memora-muted">
                      {conversation.message_count} messages
                    </span>
                  </button>

                  <button
                    type="button"
                    onClick={() =>
                      handleDeleteConversation(conversation.id)
                    }
                    aria-label={`Delete ${conversation.title}`}
                    title="Delete conversation"
                    className="rounded-lg p-1.5 text-memora-muted opacity-70 transition hover:bg-red-50 hover:text-red-600 md:opacity-0 md:group-hover:opacity-100"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </aside>

        {/* Chat window */}
        <div className="flex min-h-[620px] min-w-0 flex-col">
          <header className="flex items-center gap-3 border-b border-memora-line px-5 py-4">
            <div className="grid h-10 w-10 place-items-center rounded-2xl bg-memora-pale text-memora-green">
              <Bot size={21} />
            </div>

            <div>
              <h2 className="text-sm font-semibold">Memora companion</h2>
              <p className="text-xs text-memora-muted">
                A friendly space to talk and share your thoughts
              </p>
            </div>
          </header>

          {error && (
            <div
              role="alert"
              className="mx-5 mt-4 rounded-xl bg-red-50 px-4 py-3 text-xs text-red-700"
            >
              {error}
            </div>
          )}

          <div className="flex-1 space-y-4 overflow-y-auto p-5">
            {loadingConversation ? (
              <div className="flex h-full items-center justify-center gap-2 text-sm text-memora-muted">
                <Loader2 size={18} className="animate-spin" />
                Opening conversation...
              </div>
            ) : !activeConversation ? (
              <div className="flex h-full min-h-[350px] flex-col items-center justify-center text-center">
                <div className="mb-4 grid h-16 w-16 place-items-center rounded-3xl bg-memora-pale text-memora-green">
                  <MessageCircle size={30} />
                </div>

                <h3 className="text-lg font-semibold">
                  A friendly conversation starts here
                </h3>

                <p className="mt-2 max-w-sm text-sm leading-6 text-memora-muted">
                  Start a new conversation with Memora. You can talk about
                  your day, share memories, or simply have a chat.
                </p>

                <button
                  type="button"
                  onClick={handleNewConversation}
                  disabled={creating}
                  className="mt-5 inline-flex items-center gap-2 rounded-xl bg-memora-green px-4 py-3 text-sm font-medium text-white transition hover:opacity-90 disabled:opacity-50"
                >
                  <Plus size={16} />
                  Start chatting
                </button>
              </div>
            ) : messages.length === 0 ? (
              <div className="flex min-h-[350px] flex-col items-center justify-center text-center">
                <div className="mb-3 grid h-12 w-12 place-items-center rounded-2xl bg-memora-pale text-memora-green">
                  <MessageCircle size={24} />
                </div>
                <h3 className="font-semibold">Hello! I'm Memora.</h3>
                <p className="mt-2 max-w-sm text-sm leading-6 text-memora-muted">
                  How are you feeling today? I'm here to listen.
                </p>
              </div>
            ) : (
              messages.map((item) => (
                <div
                  key={item.id}
                  className={`flex ${
                    item.role === "user" ? "justify-end" : "justify-start"
                  }`}
                >
                  <div
                    className={`max-w-[85%] rounded-2xl px-4 py-3 ${
                      item.role === "user"
                        ? "rounded-br-md bg-memora-green text-white"
                        : "rounded-bl-md bg-memora-canvas text-memora-ink"
                    }`}
                  >
                    <p className="whitespace-pre-wrap break-words text-sm leading-6">
                      {item.content}
                    </p>
                    <p
                      className={`mt-2 text-[10px] ${
                        item.role === "user"
                          ? "text-white/70"
                          : "text-memora-muted"
                      }`}
                    >
                      {formatMessageTime(item.created_at)}
                    </p>
                  </div>
                </div>
              ))
            )}

            {sending && (
              <div className="flex justify-start">
                <div
                  role="status"
                  className="flex items-center gap-2 rounded-2xl bg-memora-canvas px-4 py-3 text-xs text-memora-muted"
                >
                  <Loader2 size={15} className="animate-spin" />
                  Memora is thinking...
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          <form
            onSubmit={handleSendMessage}
            className="border-t border-memora-line p-4"
          >
            <div className="flex items-end gap-2 rounded-2xl border border-memora-line bg-memora-canvas p-2">
              <textarea
                value={message}
                onChange={(event) => setMessage(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && !event.shiftKey) {
                    event.preventDefault();
                    event.currentTarget.form?.requestSubmit();
                  }
                }}
                placeholder="Write a message to Memora..."
                rows={2}
                maxLength={4000}
                disabled={!activeConversation || sending}
                aria-label="Message to Memora"
                className="min-h-[48px] max-h-32 flex-1 resize-y bg-transparent px-2 py-2 text-sm outline-none placeholder:text-memora-muted disabled:opacity-50"
              />

              <button
                type="submit"
                disabled={!activeConversation || !message.trim() || sending}
                aria-label="Send message"
                className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-memora-green text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-40"
              >
                <Send size={17} />
              </button>
            </div>

            <p className="mt-2 text-center text-[10px] text-memora-muted">
              Memora is an AI companion, not a medical professional.
              Avoid sharing passwords or sensitive information.
            </p>
          </form>
        </div>
      </div>
    </section>
  );
}
