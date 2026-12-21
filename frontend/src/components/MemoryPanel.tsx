
import { useCallback, useEffect, useState } from "react";
import {
  NotebookPen,
  Plus,
  LoaderCircle,
  Pencil,
  Trash2,
  Save,
  X,
} from "lucide-react";

import {
  createMemory,
  getMemories,
  updateMemory,
  deleteMemory,
  type Memory,
} from "../lib/api";

function MemoryPanel() {
  const [memories, setMemories] = useState<Memory[]>([]);

  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");

  const [editingId, setEditingId] = useState<string | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [editContent, setEditContent] = useState("");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [updating, setUpdating] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const loadMemories = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const data = await getMemories();
      setMemories(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not load memories."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadMemories();
  }, [loadMemories]);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!title.trim() || !content.trim()) {
      setError("Please enter both a title and a memory.");
      return;
    }

    setSaving(true);
    setError("");
    setSuccess("");

    try {
      const newMemory = await createMemory({
        title: title.trim(),
        content: content.trim(),
      });

      setMemories((current) => [newMemory, ...current]);
      setTitle("");
      setContent("");
      setSuccess("Memory saved successfully.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not save your memory."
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
          memory.id === id ? updatedMemory : memory
        )
      );

      cancelEditing();
      setSuccess("Memory updated successfully.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not update your memory."
      );
    } finally {
      setUpdating(false);
    }
  }

  async function handleDelete(memory: Memory) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${memory.title}"? This action cannot be undone.`
    );

    if (!confirmed) return;

    setDeletingId(memory.id);
    setError("");
    setSuccess("");

    try {
      await deleteMemory(memory.id);

      setMemories((current) =>
        current.filter((item) => item.id !== memory.id)
      );

      if (editingId === memory.id) {
        cancelEditing();
      }

      setSuccess("Memory deleted successfully.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not delete your memory."
      );
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <article className="rounded-3xl bg-white p-6 shadow-soft">
      <div className="mb-5 flex items-center gap-3">
        <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#f7eee4] text-[#9b7043]">
          <NotebookPen size={21} />
        </div>

        <div>
          <h2 className="text-lg font-semibold">Memory corner</h2>
          <p className="text-sm text-memora-muted">
            Keep the little details you want to remember.
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <input
          type="text"
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          placeholder="Memory title"
          maxLength={120}
          className="w-full rounded-xl border border-memora-line px-4 py-3 text-sm outline-none focus:border-memora-green"
        />

        <textarea
          value={content}
          onChange={(event) => setContent(event.target.value)}
          placeholder="Write something you want to remember..."
          rows={3}
          maxLength={5000}
          className="w-full resize-y rounded-xl border border-memora-line px-4 py-3 text-sm outline-none focus:border-memora-green"
        />

        <button
          type="submit"
          disabled={saving || !title.trim() || !content.trim()}
          className="inline-flex items-center gap-2 rounded-xl bg-memora-green px-4 py-3 text-sm font-semibold text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {saving ? (
            <LoaderCircle size={16} className="animate-spin" />
          ) : (
            <Plus size={16} />
          )}
          {saving ? "Saving..." : "Save memory"}
        </button>
      </form>

      {error && (
        <p role="alert" className="mt-4 text-sm text-red-600">
          {error}
        </p>
      )}

      {success && (
        <p role="status" className="mt-4 text-sm text-green-700">
          {success}
        </p>
      )}

      <div className="mt-6 border-t border-memora-line pt-5">
        <h3 className="mb-3 text-sm font-semibold">Your saved memories</h3>

        {loading ? (
          <p className="text-sm text-memora-muted">Loading memories...</p>
        ) : memories.length === 0 ? (
          <p className="rounded-xl border border-dashed border-memora-line p-4 text-sm text-memora-muted">
            No memories saved yet. Your first memory can go here.
          </p>
        ) : (
          <div className="space-y-3">
            {memories.map((memory) => {
              const isEditing = editingId === memory.id;
              const isDeleting = deletingId === memory.id;

              return (
                <div
                  key={memory.id}
                  className="rounded-xl border border-memora-line p-4"
                >
                  {isEditing ? (
                    <div className="space-y-3">
                      <input
                        type="text"
                        value={editTitle}
                        onChange={(event) => setEditTitle(event.target.value)}
                        maxLength={120}
                        aria-label="Edit memory title"
                        className="w-full rounded-xl border border-memora-line px-3 py-2 text-sm outline-none focus:border-memora-green"
                      />

                      <textarea
                        value={editContent}
                        onChange={(event) =>
                          setEditContent(event.target.value)
                        }
                        rows={4}
                        maxLength={5000}
                        aria-label="Edit memory content"
                        className="w-full resize-y rounded-xl border border-memora-line px-3 py-2 text-sm outline-none focus:border-memora-green"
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
                          className="inline-flex items-center gap-2 rounded-lg bg-memora-green px-3 py-2 text-xs font-semibold text-white disabled:opacity-50"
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
                          className="inline-flex items-center gap-2 rounded-lg border border-memora-line px-3 py-2 text-xs font-semibold text-memora-muted disabled:opacity-50"
                        >
                          <X size={14} />
                          Cancel
                        </button>
                      </div>
                    </div>
                  ) : (
                    <>
                      <h4 className="text-sm font-semibold">
                        {memory.title}
                      </h4>

                      <p className="mt-1 whitespace-pre-wrap text-sm leading-6 text-memora-muted">
                        {memory.content}
                      </p>

                      <div className="mt-3 flex flex-wrap gap-2">
                        <button
                          type="button"
                          onClick={() => startEditing(memory)}
                          disabled={deletingId !== null}
                          className="inline-flex items-center gap-1.5 rounded-lg border border-memora-line px-3 py-2 text-xs font-medium text-memora-muted transition hover:bg-gray-50 disabled:opacity-50"
                        >
                          <Pencil size={13} />
                          Edit
                        </button>

                        <button
                          type="button"
                          onClick={() => void handleDelete(memory)}
                          disabled={deletingId !== null}
                          className="inline-flex items-center gap-1.5 rounded-lg border border-red-100 px-3 py-2 text-xs font-medium text-red-600 transition hover:bg-red-50 disabled:opacity-50"
                        >
                          {isDeleting ? (
                            <LoaderCircle
                              size={13}
                              className="animate-spin"
                            />
                          ) : (
                            <Trash2 size={13} />
                          )}
                          {isDeleting ? "Deleting..." : "Delete"}
                        </button>
                      </div>
                    </>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </article>
  );
}

export default MemoryPanel;
