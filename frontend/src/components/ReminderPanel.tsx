
import { useCallback, useEffect, useState } from "react";
import {
  CalendarCheck,
  Check,
  Clock,
  LoaderCircle,
  Plus,
  Trash2,
  X,
} from "lucide-react";

import {
  createReminder,
  deleteReminder,
  getReminders,
  updateReminder,
  type Reminder,
  type ReminderStatus,
} from "../lib/api";

function getDefaultDueDate(): string {
  const date = new Date(Date.now() + 60 * 60 * 1000);
  const localDate = new Date(
    date.getTime() - date.getTimezoneOffset() * 60 * 1000,
  );

  return localDate.toISOString().slice(0, 16);
}

function formatDueDate(value: string): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Invalid date";
  }

  return date.toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function ReminderPanel() {
  const [reminders, setReminders] = useState<Reminder[]>([]);

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [dueAt, setDueAt] = useState(getDefaultDueDate());

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [updatingId, setUpdatingId] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const loadReminders = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const data = await getReminders();

      setReminders(
        [...data].sort(
          (a, b) =>
            new Date(a.due_at).getTime() -
            new Date(b.due_at).getTime(),
        ),
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not load reminders.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadReminders();
  }, [loadReminders]);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!title.trim()) {
      setError("Please enter a reminder title.");
      return;
    }

    const selectedDate = new Date(dueAt);

    if (!dueAt || Number.isNaN(selectedDate.getTime())) {
      setError("Please select a valid date and time.");
      return;
    }

    if (selectedDate.getTime() <= Date.now()) {
      setError("Please choose a future date and time.");
      return;
    }

    setSaving(true);
    setError("");
    setSuccess("");

    try {
      const reminder = await createReminder({
        title: title.trim(),
        description: description.trim() || null,
        due_at: selectedDate.toISOString(),
      });

      setReminders((current) =>
        [...current, reminder].sort(
          (a, b) =>
            new Date(a.due_at).getTime() -
            new Date(b.due_at).getTime(),
        ),
      );

      setTitle("");
      setDescription("");
      setDueAt(getDefaultDueDate());
      setSuccess("Reminder created successfully.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not create reminder.",
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleStatusChange(
    reminder: Reminder,
    status: ReminderStatus,
  ) {
    setUpdatingId(reminder.id);
    setError("");
    setSuccess("");

    try {
      const updatedReminder = await updateReminder(reminder.id, {
        status,
      });

      setReminders((current) =>
        current.map((item) =>
          item.id === reminder.id ? updatedReminder : item,
        ),
      );

      setSuccess(
        status === "completed"
          ? "Reminder marked as completed."
          : "Reminder dismissed.",
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not update reminder.",
      );
    } finally {
      setUpdatingId(null);
    }
  }

  async function handleDelete(reminder: Reminder) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${reminder.title}"?`,
    );

    if (!confirmed) return;

    setDeletingId(reminder.id);
    setError("");
    setSuccess("");

    try {
      await deleteReminder(reminder.id);

      setReminders((current) =>
        current.filter((item) => item.id !== reminder.id),
      );

      setSuccess("Reminder deleted successfully.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Could not delete reminder.",
      );
    } finally {
      setDeletingId(null);
    }
  }

  const pendingCount = reminders.filter(
    (reminder) => reminder.status === "pending",
  ).length;

  return (
    <article className="rounded-3xl bg-white p-6 shadow-soft">
      <div className="mb-5 flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-memora-pale text-memora-green">
            <CalendarCheck size={21} />
          </div>

          <div>
            <h2 className="text-lg font-semibold">Your reminders</h2>
            <p className="text-sm text-memora-muted">
              A little help keeping track of your day.
            </p>
          </div>
        </div>

        <span className="shrink-0 rounded-full bg-memora-pale px-3 py-1 text-xs font-semibold text-memora-green">
          {pendingCount} pending
        </span>
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <label htmlFor="reminder-title" className="sr-only">
          Reminder title
        </label>
        <input
          id="reminder-title"
          type="text"
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          placeholder="What would you like to remember?"
          maxLength={120}
          required
          className="w-full rounded-xl border border-memora-line px-4 py-3 text-sm outline-none focus:border-memora-green"
        />

        <label htmlFor="reminder-description" className="sr-only">
          Optional reminder description
        </label>
        <textarea
          id="reminder-description"
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          placeholder="Add a little more detail (optional)"
          rows={2}
          maxLength={1000}
          className="w-full resize-y rounded-xl border border-memora-line px-4 py-3 text-sm outline-none focus:border-memora-green"
        />

        <div>
          <label
            htmlFor="reminder-due-at"
            className="mb-1.5 block text-xs font-medium text-memora-muted"
          >
            Date and time
          </label>
          <input
            id="reminder-due-at"
            type="datetime-local"
            value={dueAt}
            onChange={(event) => setDueAt(event.target.value)}
            required
            className="w-full rounded-xl border border-memora-line px-4 py-3 text-sm outline-none focus:border-memora-green"
          />
        </div>

        <button
          type="submit"
          disabled={saving || !title.trim() || !dueAt}
          className="inline-flex items-center gap-2 rounded-xl bg-memora-green px-4 py-3 text-sm font-semibold text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {saving ? (
            <LoaderCircle size={16} className="animate-spin" />
          ) : (
            <Plus size={16} />
          )}
          {saving ? "Creating..." : "Add reminder"}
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
        <div className="mb-3 flex items-center justify-between">
          <h3 className="text-sm font-semibold">Your scheduled reminders</h3>

          <button
            type="button"
            onClick={() => void loadReminders()}
            disabled={loading}
            className="text-xs font-medium text-memora-green hover:underline disabled:opacity-50"
          >
            Refresh
          </button>
        </div>

        {loading ? (
          <p className="text-sm text-memora-muted">
            Loading reminders...
          </p>
        ) : reminders.length === 0 ? (
          <p className="rounded-xl border border-dashed border-memora-line p-4 text-sm text-memora-muted">
            No reminders yet. Add your first reminder above.
          </p>
        ) : (
          <div className="space-y-3">
            {reminders.map((reminder) => {
              const isUpdating = updatingId === reminder.id;
              const isDeleting = deletingId === reminder.id;
              const isBusy = isUpdating || isDeleting;

              const isOverdue =
                reminder.status === "pending" &&
                new Date(reminder.due_at).getTime() < Date.now();

              return (
                <div
                  key={reminder.id}
                  className="rounded-xl border border-memora-line p-4"
                >
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="min-w-0 flex-1">
                      <h4 className="break-words text-sm font-semibold">
                        {reminder.title}
                      </h4>

                      {reminder.description && (
                        <p className="mt-1 whitespace-pre-wrap break-words text-sm leading-6 text-memora-muted">
                          {reminder.description}
                        </p>
                      )}

                      <p className="mt-2 flex items-center gap-1.5 text-xs text-memora-muted">
                        <Clock size={13} />
                        {formatDueDate(reminder.due_at)}
                      </p>
                    </div>

                    <span
                      className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-medium ${
                        reminder.status === "completed"
                          ? "bg-green-50 text-green-700"
                          : reminder.status === "dismissed"
                            ? "bg-gray-100 text-gray-600"
                            : isOverdue
                              ? "bg-red-50 text-red-600"
                              : "bg-memora-pale text-memora-green"
                      }`}
                    >
                      {isOverdue
                        ? "Overdue"
                        : reminder.status.charAt(0).toUpperCase() +
                          reminder.status.slice(1)}
                    </span>
                  </div>

                  <div className="mt-3 flex flex-wrap gap-2">
                    {reminder.status === "pending" && (
                      <>
                        <button
                          type="button"
                          onClick={() =>
                            void handleStatusChange(reminder, "completed")
                          }
                          disabled={isBusy}
                          className="inline-flex items-center gap-1.5 rounded-lg border border-green-100 px-3 py-2 text-xs font-medium text-green-700 transition hover:bg-green-50 disabled:opacity-50"
                        >
                          {isUpdating ? (
                            <LoaderCircle
                              size={13}
                              className="animate-spin"
                            />
                          ) : (
                            <Check size={13} />
                          )}
                          Complete
                        </button>

                        <button
                          type="button"
                          onClick={() =>
                            void handleStatusChange(reminder, "dismissed")
                          }
                          disabled={isBusy}
                          className="inline-flex items-center gap-1.5 rounded-lg border border-memora-line px-3 py-2 text-xs font-medium text-memora-muted transition hover:bg-gray-50 disabled:opacity-50"
                        >
                          <X size={13} />
                          Dismiss
                        </button>
                      </>
                    )}

                    <button
                      type="button"
                      onClick={() => void handleDelete(reminder)}
                      disabled={isBusy}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-red-100 px-3 py-2 text-xs font-medium text-red-600 transition hover:bg-red-50 disabled:opacity-50"
                    >
                      {isDeleting ? (
                        <LoaderCircle size={13} className="animate-spin" />
                      ) : (
                        <Trash2 size={13} />
                      )}
                      {isDeleting ? "Deleting..." : "Delete"}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </article>
  );
}

export default ReminderPanel;
