import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  BookHeart,
  CalendarDays,
  LoaderCircle,
  Pencil,
  Plus,
  Search,
  Save,
  Trash2,
  X,
} from "lucide-react";

import {
  createMemory,
  getMemories,
  updateMemory,
  deleteMemory,
  type Memory,
} from "../lib/api";

function formatDate(value: string): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Date unavailable";
  }

  return date.toLocaleDateString(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

function MemoryPanel() {
  const [memories, setMemories] = useState<Memory[]>([]);

  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [search, setSearch] = useState("");
  const [isModalOpen, setIsModalOpen] = useState(false);

  const [editingId, setEditingId] = useState<string | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [editContent, setEditContent] = useState("");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [updating, setUpdating] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const modalRef = useRef<HTMLDivElement>(null);
  const previousFocusRef = useRef<HTMLElement | null>(null);
  const titleInputRef = useRef<HTMLInputElement>(null);

  const loadMemories = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const data = await getMemories();
      setMemories(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not load memories.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadMemories();
  }, [loadMemories]);

  const filteredMemories = useMemo(() => {
    const query = search.trim().toLowerCase();

    return [...memories]
      .sort(
        (a, b) =>
          new Date(b.created_at).getTime() -
          new Date(a.created_at).getTime(),
      )
      .filter(
        (memory) =>
          !query ||
          memory.title.toLowerCase().includes(query) ||
          memory.content.toLowerCase().includes(query),
      );
  }, [memories, search]);

  function openModal() {
    previousFocusRef.current =
      document.activeElement instanceof HTMLElement
        ? document.activeElement
        : null;

    setTitle("");
    setContent("");
    setError("");
    setSuccess("");
    setIsModalOpen(true);
  }

  function closeModal() {
    if (saving) return;

    setIsModalOpen(false);
    setTitle("");
    setContent("");
    setError("");

    window.setTimeout(() => {
      previousFocusRef.current?.focus();
    }, 0);
  }

  useEffect(() => {
    if (!isModalOpen) return;

    titleInputRef.current?.focus();

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        closeModal();
        return;
      }

      if (event.key !== "Tab" || !modalRef.current) return;

      const focusable = modalRef.current.querySelectorAll<HTMLElement>(
        'input:not(:disabled), textarea:not(:disabled), button:not(:disabled)',
      );

      if (focusable.length === 0) return;

      const first = focusable[0];
      const last = focusable[focusable.length - 1];

      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }

    document.addEventListener("keydown", handleKeyDown);

    return () => {
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [isModalOpen, saving]);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!title.trim() || !content.trim()) {
      setError("Please enter both a title and a memory.");
      return;
    }

    setSaving(true);
    setError("");

    try {
      const newMemory = await createMemory({
        title: title.trim(),
        content: content.trim(),
      });

      setMemories((current) => [newMemory, ...current]);
      setIsModalOpen(false);
      setTitle("");
      setContent("");
      setSuccess("Memory saved successfully.");

      window.setTimeout(() => {
        previousFocusRef.current?.focus();
      }, 0);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not save your memory.",
      );
    } finally {
      setSaving(false);
    }
  }

  function startEditing(memory: Memory) {
    setEditingId(memory.id);
    setEditTitle(memory.title);
    setEditContent(memory.content);
    setError("");
    setSuccess("");
  }

  function cancelEditing() {
    setEditingId(null);
    setEditTitle("");
    setEditContent("");
  }

  async function handleUpdate(id: string) {
    if (!editTitle.trim() || !editContent.trim()) {
      setError("Please enter both a title and memory.");
      return;
    }

    setUpdating(true);
    setError("");
    setSuccess("");

    try {
      const updatedMemory = await updateMemory(id, {
        title: editTitle.trim(),
        content: editContent.trim(),
      });

      setMemories((current) =>
        current.map((memory) =>
          memory.id === id ? updatedMemory : memory,
        ),
      );

      cancelEditing();
      setSuccess("Memory updated successfully.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not update your memory.",
      );
    } finally {
      setUpdating(false);
    }
  }

  async function handleDelete(memory: Memory) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${memory.title}"? This action cannot be undone.`,
    );

    if (!confirmed) return;

    setDeletingId(memory.id);
    setError("");
    setSuccess("");

    try {
      await deleteMemory(memory.id);

      setMemories((current) =>
        current.filter((item) => item.id !== memory.id),
      );

      if (editingId === memory.id) {
        cancelEditing();
      }

      setSuccess("Memory deleted successfully.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not delete your memory.",
      );
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <section className="space-y-6">
      <div className="rounded-3xl border border-memora-line bg-white p-6 shadow-soft sm:p-8">
        <div className="flex flex-col gap-5 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-4">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-[#f7eee4] text-[#9b7043]">
              <BookHeart size={23} />
            </div>

            <div>
              <h2 className="text-xl font-semibold">My Memory Library</h2>
              <p className="mt-1 max-w-lg text-sm leading-6 text-memora-muted">
                Your personal collection of thoughts, stories and little
                details worth remembering.
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={openModal}
            className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-memora-green px-5 py-3 text-sm font-semibold text-white transition hover:opacity-90"
          >
            <Plus size={17} />
            Add Memory
          </button>
        </div>

        <div className="mt-7 grid gap-3 sm:grid-cols-2">
          <div className="rounded-2xl bg-memora-canvas p-4">
            <div className="flex items-center gap-2 text-memora-muted">
              <BookHeart size={17} />
              <span className="text-xs font-medium">Saved memories</span>
            </div>

            <p className="mt-2 text-2xl font-semibold tabular-nums">
              {loading ? "—" : memories.length}
            </p>
          </div>

          <div className="rounded-2xl bg-memora-canvas p-4">
            <div className="flex items-center gap-2 text-memora-muted">
              <CalendarDays size={17} />
              <span className="text-xs font-medium">Latest activity</span>
            </div>

            <p className="mt-2 text-lg font-semibold">
              {loading || memories.length === 0
                ? "—"
                : formatDate(
                    [...memories].sort(
                      (a, b) =>
                        new Date(b.created_at).getTime() -
                        new Date(a.created_at).getTime(),
                    )[0].created_at,
                  )}
            </p>
          </div>
        </div>
      </div>

      <div className="rounded-3xl border border-memora-line bg-white p-6 shadow-soft sm:p-8">
        <div className="mb-5 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h3 className="text-lg font-semibold">Your collection</h3>
            <p className="mt-1 text-sm text-memora-muted">
              Browse and revisit your saved memories.
            </p>
          </div>

          <span className="text-xs text-memora-muted">
            {loading
              ? "Loading..."
              : `${filteredMemories.length} ${
                  filteredMemories.length === 1 ? "memory" : "memories"
                }`}
          </span>
        </div>

        <label className="relative block">
          <Search
            size={18}
            className="absolute left-4 top-1/2 -translate-y-1/2 text-memora-muted"
          />
          <input
            type="search"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search by title or memory content..."
            aria-label="Search memories"
            className="w-full rounded-xl border border-memora-line py-3 pl-11 pr-4 text-sm outline-none transition focus:border-memora-green"
          />
        </label>

        {error && !isModalOpen && (
          <p role="alert" className="mt-4 text-sm text-red-600">
            {error}
          </p>
        )}

        {success && (
          <p role="status" className="mt-4 text-sm text-green-700">
            {success}
          </p>
        )}

        {loading ? (
          <div className="flex items-center justify-center gap-2 py-12 text-sm text-memora-muted">
            <LoaderCircle size={17} className="animate-spin" />
            Loading your memories...
          </div>
        ) : error && memories.length === 0 ? (
          <div className="mt-5 rounded-xl border border-dashed border-memora-line p-6 text-center">
            <p className="text-sm text-memora-muted">
              Your memories could not be loaded.
            </p>
            <button
              type="button"
              onClick={() => void loadMemories()}
              className="mt-3 text-sm font-semibold text-memora-green hover:underline"
            >
              Try again
            </button>
          </div>
        ) : filteredMemories.length === 0 ? (
          <div className="mt-5 rounded-2xl border border-dashed border-memora-line px-5 py-12 text-center">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-memora-canvas text-memora-muted">
              <BookHeart size={23} />
            </div>

            <h4 className="mt-4 font-semibold">
              {search.trim()
                ? "No matching memories"
                : "Your library is waiting"}
            </h4>

            <p className="mx-auto mt-2 max-w-sm text-sm leading-6 text-memora-muted">
              {search.trim()
                ? "Try another search term to find what you're looking for."
                : "Save your first special thought, story or little detail."}
            </p>

            {!search.trim() && (
              <button
                type="button"
                onClick={openModal}
                className="mt-5 inline-flex items-center gap-2 rounded-xl bg-memora-green px-4 py-3 text-sm font-semibold text-white hover:opacity-90"
              >
                <Plus size={16} />
                Add your first memory
              </button>
            )}
          </div>
        ) : (
          <div className="mt-5 grid gap-4 md:grid-cols-2">
            {filteredMemories.map((memory) => {
              const isEditing = editingId === memory.id;
              const isDeleting = deletingId === memory.id;

              return (
                <article
                  key={memory.id}
                  className="min-w-0 rounded-2xl border border-memora-line p-5 transition hover:shadow-sm"
                >
                  {isEditing ? (
                    <div className="space-y-3">
                      <label className="block text-xs font-medium text-memora-muted">
                        Memory title
                      </label>

                      <input
                        type="text"
                        value={editTitle}
                        onChange={(event) => setEditTitle(event.target.value)}
                        maxLength={120}
                        aria-label="Edit memory title"
                        className="w-full rounded-xl border border-memora-line px-3 py-3 text-sm outline-none focus:border-memora-green"
                      />

                      <label className="block text-xs font-medium text-memora-muted">
                        Memory content
                      </label>

                      <textarea
                        value={editContent}
                        onChange={(event) =>
                          setEditContent(event.target.value)
                        }
                        rows={5}
                        maxLength={5000}
                        aria-label="Edit memory content"
                        className="w-full resize-y rounded-xl border border-memora-line px-3 py-3 text-sm leading-6 outline-none focus:border-memora-green"
                      />

                      <div className="flex flex-wrap gap-2">
                        <button
                          type="button"
                          onClick={() => void handleUpdate(memory.id)}
                          disabled={
                            updating ||
                            !editTitle.trim() ||
                            !editContent.trim()
                          }
                          className="inline-flex items-center gap-2 rounded-lg bg-memora-green px-4 py-2.5 text-xs font-semibold text-white disabled:opacity-50"
                        >
                          {updating ? (
                            <LoaderCircle
                              size={14}
                              className="animate-spin"
                            />
                          ) : (
                            <Save size={14} />
                          )}
                          {updating ? "Saving..." : "Save changes"}
                        </button>

                        <button
                          type="button"
                          onClick={cancelEditing}
                          disabled={updating}
                          className="inline-flex items-center gap-2 rounded-lg border border-memora-line px-4 py-2.5 text-xs font-semibold text-memora-muted disabled:opacity-50"
                        >
                          <X size={14} />
                          Cancel
                        </button>
                      </div>
                    </div>
                  ) : (
                    <>
                      <div className="flex items-start justify-between gap-3">
                        <h4 className="min-w-0 break-words text-base font-semibold">
                          {memory.title}
                        </h4>

                        <span className="shrink-0 rounded-lg bg-memora-canvas p-2 text-memora-muted">
                          <BookHeart size={17} />
                        </span>
                      </div>

                      <p className="mt-3 whitespace-pre-wrap break-words text-sm leading-7 text-memora-muted">
                        {memory.content}
                      </p>

                      <div className="mt-5 flex items-center justify-between gap-3 border-t border-memora-line pt-4">
                        <span className="text-xs text-memora-muted">
                          Saved {formatDate(memory.created_at)}
                        </span>

                        <div className="flex shrink-0 gap-2">
                          <button
                            type="button"
                            onClick={() => startEditing(memory)}
                            disabled={deletingId !== null}
                            aria-label={`Edit ${memory.title}`}
                            className="rounded-lg border border-memora-line p-2.5 text-memora-muted transition hover:bg-memora-canvas disabled:opacity-50"
                          >
                            <Pencil size={15} />
                          </button>

                          <button
                            type="button"
                            onClick={() => void handleDelete(memory)}
                            disabled={deletingId !== null}
                            aria-label={`Delete ${memory.title}`}
                            className="rounded-lg border border-red-100 p-2.5 text-red-600 transition hover:bg-red-50 disabled:opacity-50"
                          >
                            {isDeleting ? (
                              <LoaderCircle
                                size={15}
                                className="animate-spin"
                              />
                            ) : (
                              <Trash2 size={15} />
                            )}
                          </button>
                        </div>
                      </div>
                    </>
                  )}
                </article>
              );
            })}
          </div>
        )}
      </div>

      {isModalOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-black/40 p-4"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) {
              closeModal();
            }
          }}
        >
          <div
            ref={modalRef}
            role="dialog"
            aria-modal="true"
            aria-labelledby="memory-modal-title"
            aria-describedby="memory-modal-description"
            className="my-auto w-full max-w-lg rounded-3xl bg-white p-6 shadow-2xl sm:p-8"
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#f7eee4] text-[#9b7043]">
                  <BookHeart size={21} />
                </div>

                <h3
                  id="memory-modal-title"
                  className="mt-4 text-xl font-semibold"
                >
                  Add a new memory
                </h3>

                <p
                  id="memory-modal-description"
                  className="mt-1 text-sm leading-6 text-memora-muted"
                >
                  Write down a thought, story or detail you'd like to keep.
                </p>
              </div>

              <button
                type="button"
                onClick={closeModal}
                disabled={saving}
                aria-label="Close add memory dialog"
                className="rounded-xl p-2 text-memora-muted transition hover:bg-memora-canvas disabled:opacity-50"
              >
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="mt-6 space-y-4">
              <div>
                <label
                  htmlFor="new-memory-title"
                  className="mb-2 block text-sm font-medium"
                >
                  Memory title
                </label>

                <input
                  ref={titleInputRef}
                  id="new-memory-title"
                  type="text"
                  value={title}
                  onChange={(event) => setTitle(event.target.value)}
                  placeholder="Give your memory a name"
                  maxLength={120}
                  required
                  className="w-full rounded-xl border border-memora-line px-4 py-3 text-sm outline-none transition focus:border-memora-green"
                />
              </div>

              <div>
                <label
                  htmlFor="new-memory-content"
                  className="mb-2 block text-sm font-medium"
                >
                  Your memory
                </label>

                <textarea
                  id="new-memory-content"
                  value={content}
                  onChange={(event) => setContent(event.target.value)}
                  placeholder="Write something you want to remember..."
                  rows={6}
                  maxLength={5000}
                  required
                  className="w-full resize-y rounded-xl border border-memora-line px-4 py-3 text-sm leading-6 outline-none transition focus:border-memora-green"
                />

                <p className="mt-1 text-right text-xs text-memora-muted">
                  {content.length}/5000 characters
                </p>
              </div>

              {error && (
                <p role="alert" className="text-sm text-red-600">
                  {error}
                </p>
              )}

              <div className="flex flex-col-reverse gap-2 pt-2 sm:flex-row sm:justify-end">
                <button
                  type="button"
                  onClick={closeModal}
                  disabled={saving}
                  className="rounded-xl border border-memora-line px-5 py-3 text-sm font-semibold text-memora-muted transition hover:bg-memora-canvas disabled:opacity-50"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={saving || !title.trim() || !content.trim()}
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-memora-green px-5 py-3 text-sm font-semibold text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {saving ? (
                    <LoaderCircle size={16} className="animate-spin" />
                  ) : (
                    <Plus size={16} />
                  )}
                  {saving ? "Saving..." : "Save memory"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </section>
  );
}

export default MemoryPanel;