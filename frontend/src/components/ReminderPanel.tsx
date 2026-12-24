
import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import {
  CalendarCheck,
  CalendarDays,
  Check,
  Clock,
  LoaderCircle,
  Plus,
  Search,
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

type ReminderFilter = "all" | ReminderStatus;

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
    return "Date unavailable";
  }

  return date.toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function isOverdue(reminder: Reminder): boolean {
  return (
    reminder.status === "pending" &&
    new Date(reminder.due_at).getTime() < Date.now()
  );
}

function getStatusLabel(reminder: Reminder): string {
  return (
    reminder.status.charAt(0).toUpperCase() +
    reminder.status.slice(1)
  );
}
function getStatusClasses(reminder: Reminder): string {
  switch (reminder.status) {
    case "completed":
      return "bg-green-50 text-green-700";
    case "dismissed":
      return "bg-gray-100 text-gray-600";
    default:
      return "bg-memora-pale text-memora-green";
  }
}
function ReminderPanel() {
  const [reminders, setReminders] = useState<Reminder[]>([]);

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [dueAt, setDueAt] = useState(getDefaultDueDate());

  const [search, setSearch] = useState("");
  const [activeFilter, setActiveFilter] =
    useState<ReminderFilter>("all");
  const [isModalOpen, setIsModalOpen] = useState(false);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [updatingId, setUpdatingId] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const modalRef = useRef<HTMLDivElement>(null);
  const previousFocusRef = useRef<HTMLElement | null>(null);
  const titleInputRef = useRef<HTMLInputElement>(null);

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

  const counts = useMemo(() => {
    return {
      pending: reminders.filter(
        (reminder) => reminder.status === "pending",
      ).length,
      overdue: reminders.filter(isOverdue).length,
      completed: reminders.filter(
        (reminder) => reminder.status === "completed",
      ).length,
      dismissed: reminders.filter(
        (reminder) => reminder.status === "dismissed",
      ).length,
    };
  }, [reminders]);

  const filteredReminders = useMemo(() => {
    const query = search.trim().toLowerCase();

    return [...reminders]
      .sort(
        (a, b) =>
          new Date(a.due_at).getTime() -
          new Date(b.due_at).getTime(),
      )
      .filter((reminder) => {
        const matchesSearch =
          !query ||
          reminder.title.toLowerCase().includes(query) ||
          (reminder.description ?? "").toLowerCase().includes(query);

        const matchesFilter =
          activeFilter === "all" ||
          reminder.status === activeFilter;

        return matchesSearch && matchesFilter;
      });
  }, [reminders, search, activeFilter]);

  function openModal() {
    previousFocusRef.current =
      document.activeElement instanceof HTMLElement
        ? document.activeElement
        : null;

    setTitle("");
    setDescription("");
    setDueAt(getDefaultDueDate());
    setError("");
    setSuccess("");
    setIsModalOpen(true);
  }

  function closeModal() {
    if (saving) return;

    setIsModalOpen(false);
    setTitle("");
    setDescription("");
    setDueAt(getDefaultDueDate());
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
      } else if (
        !event.shiftKey &&
        document.activeElement === last
      ) {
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

      setIsModalOpen(false);
      setTitle("");
      setDescription("");
      setDueAt(getDefaultDueDate());
      setSuccess("Reminder created successfully.");

      window.setTimeout(() => {
        previousFocusRef.current?.focus();
      }, 0);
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

  const filters: { id: ReminderFilter; label: string; count?: number }[] = [
    { id: "all", label: "All reminders", count: reminders.length },
    { id: "pending", label: "Pending", count: counts.pending },
    { id: "completed", label: "Completed", count: counts.completed },
    { id: "dismissed", label: "Dismissed", count: counts.dismissed },
  ];

  return (
    <section className="space-y-6">
      <div className="rounded-3xl border border-memora-line bg-white p-6 shadow-soft sm:p-8">
        <div className="flex flex-col gap-5 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-4">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-memora-pale text-memora-green">
              <CalendarCheck size={23} />
            </div>

            <div>
              <h2 className="text-xl font-semibold">My Reminders</h2>
              <p className="mt-1 max-w-lg text-sm leading-6 text-memora-muted">
                Keep track of the little things that make your day easier.
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={openModal}
            className="inline-flex shrink-0 items-center justify-center gap-2 rounded-xl bg-memora-green px-5 py-3 text-sm font-semibold text-white transition hover:opacity-90"
          >
            <Plus size={17} />
            Add Reminder
          </button>
        </div>

        <div className="mt-7 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-2xl bg-memora-canvas p-4">
            <div className="flex items-center gap-2 text-memora-muted">
              <Clock size={17} />
              <span className="text-xs font-medium">Pending</span>
            </div>
            <p className="mt-2 text-2xl font-semibold tabular-nums">
              {loading ? "—" : counts.pending}
            </p>
          </div>

          <div className="rounded-2xl bg-red-50 p-4">
            <div className="flex items-center gap-2 text-red-700">
              <CalendarDays size={17} />
              <span className="text-xs font-medium">Overdue</span>
            </div>
            <p className="mt-2 text-2xl font-semibold tabular-nums text-red-700">
              {loading ? "—" : counts.overdue}
            </p>
          </div>

          <div className="rounded-2xl bg-memora-canvas p-4">
            <div className="flex items-center gap-2 text-memora-muted">
              <Check size={17} />
              <span className="text-xs font-medium">Completed</span>
            </div>
            <p className="mt-2 text-2xl font-semibold tabular-nums">
              {loading ? "—" : counts.completed}
            </p>
          </div>

          <div className="rounded-2xl bg-memora-canvas p-4">
            <div className="flex items-center gap-2 text-memora-muted">
              <X size={17} />
              <span className="text-xs font-medium">Dismissed</span>
            </div>
            <p className="mt-2 text-2xl font-semibold tabular-nums">
              {loading ? "—" : counts.dismissed}
            </p>
          </div>
        </div>
      </div>

      <div className="rounded-3xl border border-memora-line bg-white p-6 shadow-soft sm:p-8">
        <div className="mb-5 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h3 className="text-lg font-semibold">Your schedule</h3>
            <p className="mt-1 text-sm text-memora-muted">
              Browse and manage your reminders.
            </p>
          </div>

          <button
            type="button"
            onClick={() => void loadReminders()}
            disabled={loading}
            className="self-start text-xs font-medium text-memora-green hover:underline disabled:opacity-50"
          >
            Refresh
          </button>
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
            placeholder="Search by title or description..."
            aria-label="Search reminders"
            className="w-full rounded-xl border border-memora-line py-3 pl-11 pr-4 text-sm outline-none transition focus:border-memora-green"
          />
        </label>

        <div className="mt-4 flex flex-wrap gap-2" aria-label="Reminder filters">
          {filters.map((filter) => {
            const active = activeFilter === filter.id;

            return (
              <button
                key={filter.id}
                type="button"
                onClick={() => setActiveFilter(filter.id)}
                aria-pressed={active}
                className={`rounded-xl px-3 py-2 text-xs font-medium transition ${
                  active
                    ? "bg-memora-green text-white"
                    : "border border-memora-line text-memora-muted hover:bg-memora-canvas"
                }`}
              >
                {filter.label}
                {filter.count !== undefined && (
                  <span className="ml-1.5 opacity-75">
                    {filter.count}
                  </span>
                )}
              </button>
            );
          })}
        </div>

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
            Loading your reminders...
          </div>
        ) : error && reminders.length === 0 ? (
          <div className="mt-5 rounded-xl border border-dashed border-memora-line p-6 text-center">
            <p className="text-sm text-memora-muted">
              Your reminders could not be loaded.
            </p>
            <button
              type="button"
              onClick={() => void loadReminders()}
              className="mt-3 text-sm font-semibold text-memora-green hover:underline"
            >
              Try again
            </button>
          </div>
        ) : filteredReminders.length === 0 ? (
          <div className="mt-5 rounded-2xl border border-dashed border-memora-line px-5 py-12 text-center">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-memora-canvas text-memora-muted">
              <CalendarCheck size={23} />
            </div>

            <h4 className="mt-4 font-semibold">
              {search.trim()
                ? "No matching reminders"
                : activeFilter !== "all"
                  ? `No ${activeFilter} reminders`
                  : "Your schedule is clear"}
            </h4>

            <p className="mx-auto mt-2 max-w-sm text-sm leading-6 text-memora-muted">
              {search.trim()
                ? "Try another search term to find what you're looking for."
                : activeFilter !== "all"
                  ? "There are no reminders in this category right now."
                  : "Add a reminder whenever there is something you would like to keep track of."}
            </p>

            {!search.trim() && activeFilter === "all" && (
              <button
                type="button"
                onClick={openModal}
                className="mt-5 inline-flex items-center gap-2 rounded-xl bg-memora-green px-4 py-3 text-sm font-semibold text-white hover:opacity-90"
              >
                <Plus size={16} />
                Add your first reminder
              </button>
            )}
          </div>
        ) : (
          <div className="mt-5 space-y-3">
            {filteredReminders.map((reminder) => {
              const isUpdating = updatingId === reminder.id;
              const isDeleting = deletingId === reminder.id;
              const isBusy = isUpdating || isDeleting;
              const overdue = isOverdue(reminder);

              return (
                <article
                  key={reminder.id}
                  className="rounded-2xl border border-memora-line p-5 transition hover:shadow-sm"
                >
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                    <div className="min-w-0 flex-1">
                      <h4 className="break-words text-base font-semibold">
                        {reminder.title}
                      </h4>

                      {reminder.description && (
                        <p className="mt-2 whitespace-pre-wrap break-words text-sm leading-6 text-memora-muted">
                          {reminder.description}
                        </p>
                      )}

                      <p className="mt-3 flex items-center gap-2 text-xs text-memora-muted">
                        <Clock size={14} />
                        {formatDueDate(reminder.due_at)}
                      </p>
                    </div>

                    <div className="flex shrink-0 items-center gap-2 self-start">
                      <span
                        className={`rounded-full px-3 py-1.5 text-xs font-medium ${getStatusClasses(reminder)}`}
                      >
                        {getStatusLabel(reminder)}
                      </span>

                      {overdue && (
                        <span className="rounded-full bg-red-50 px-3 py-1.5 text-xs font-medium text-red-600">
                          Overdue
                        </span>
                      )}
                    </div>
                  </div>

                  <div className="mt-4 flex flex-wrap gap-2 border-t border-memora-line pt-4">
                    {reminder.status === "pending" && (
                      <>
                        <button
                          type="button"
                          onClick={() =>
                            void handleStatusChange(reminder, "completed")
                          }
                          disabled={isBusy}
                          className="inline-flex items-center gap-1.5 rounded-lg border border-green-100 px-3 py-2.5 text-xs font-medium text-green-700 transition hover:bg-green-50 disabled:opacity-50"
                        >
                          {isUpdating ? (
                            <LoaderCircle
                              size={14}
                              className="animate-spin"
                            />
                          ) : (
                            <Check size={14} />
                          )}
                          Complete
                        </button>

                        <button
                          type="button"
                          onClick={() =>
                            void handleStatusChange(reminder, "dismissed")
                          }
                          disabled={isBusy}
                          className="inline-flex items-center gap-1.5 rounded-lg border border-memora-line px-3 py-2.5 text-xs font-medium text-memora-muted transition hover:bg-gray-50 disabled:opacity-50"
                        >
                          <X size={14} />
                          Dismiss
                        </button>
                      </>
                    )}

                    <button
                      type="button"
                      onClick={() => void handleDelete(reminder)}
                      disabled={isBusy}
                      aria-label={`Delete ${reminder.title}`}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-red-100 px-3 py-2.5 text-xs font-medium text-red-600 transition hover:bg-red-50 disabled:opacity-50"
                    >
                      {isDeleting ? (
                        <LoaderCircle
                          size={14}
                          className="animate-spin"
                        />
                      ) : (
                        <Trash2 size={14} />
                      )}
                      {isDeleting ? "Deleting..." : "Delete"}
                    </button>
                  </div>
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
            aria-labelledby="reminder-modal-title"
            aria-describedby="reminder-modal-description"
            className="my-auto w-full max-w-lg rounded-3xl bg-white p-6 shadow-2xl sm:p-8"
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-memora-pale text-memora-green">
                  <CalendarCheck size={21} />
                </div>

                <h3
                  id="reminder-modal-title"
                  className="mt-4 text-xl font-semibold"
                >
                  Add a new reminder
                </h3>

                <p
                  id="reminder-modal-description"
                  className="mt-1 text-sm leading-6 text-memora-muted"
                >
                  Add something you would like to remember and when it is due.
                </p>
              </div>

              <button
                type="button"
                onClick={closeModal}
                disabled={saving}
                aria-label="Close add reminder dialog"
                className="rounded-xl p-2 text-memora-muted transition hover:bg-memora-canvas disabled:opacity-50"
              >
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="mt-6 space-y-4">
              <div>
                <label
                  htmlFor="new-reminder-title"
                  className="mb-2 block text-sm font-medium"
                >
                  Reminder title
                </label>

                <input
                  ref={titleInputRef}
                  id="new-reminder-title"
                  type="text"
                  value={title}
                  onChange={(event) => setTitle(event.target.value)}
                  placeholder="What would you like to remember?"
                  maxLength={120}
                  required
                  className="w-full rounded-xl border border-memora-line px-4 py-3 text-sm outline-none transition focus:border-memora-green"
                />
              </div>

              <div>
                <label
                  htmlFor="new-reminder-description"
                  className="mb-2 block text-sm font-medium"
                >
                  Description
                  <span className="ml-1 font-normal text-memora-muted">
                    (optional)
                  </span>
                </label>

                <textarea
                  id="new-reminder-description"
                  value={description}
                  onChange={(event) => setDescription(event.target.value)}
                  placeholder="Add a little more detail..."
                  rows={3}
                  maxLength={1000}
                  className="w-full resize-y rounded-xl border border-memora-line px-4 py-3 text-sm leading-6 outline-none transition focus:border-memora-green"
                />

                <p className="mt-1 text-right text-xs text-memora-muted">
                  {description.length}/1000 characters
                </p>
              </div>

              <div>
                <label
                  htmlFor="new-reminder-due-at"
                  className="mb-2 block text-sm font-medium"
                >
                  Date and time
                </label>

                <input
                  id="new-reminder-due-at"
                  type="datetime-local"
                  value={dueAt}
                  onChange={(event) => setDueAt(event.target.value)}
                  required
                  className="w-full rounded-xl border border-memora-line px-4 py-3 text-sm outline-none transition focus:border-memora-green"
                />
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
                  disabled={saving || !title.trim() || !dueAt}
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-memora-green px-5 py-3 text-sm font-semibold text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {saving ? (
                    <LoaderCircle size={16} className="animate-spin" />
                  ) : (
                    <Plus size={16} />
                  )}
                  {saving ? "Creating..." : "Save reminder"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </section>
  );
}

export default ReminderPanel;
