
import { useEffect, useState } from "react";
import {
  CalendarCheck,
  Clock,
  NotebookPen,
  ArrowRight,
  LoaderCircle,
} from "lucide-react";

import {
  getMemories,
  getReminders,
  type Memory,
  type Reminder,
} from "../lib/api";

type DashboardView = "memories" | "reminders";

interface DashboardSummaryProps {
  onNavigate: (view: DashboardView) => void;
}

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

function DashboardSummary({ onNavigate }: DashboardSummaryProps) {
  const [memories, setMemories] = useState<Memory[]>([]);
  const [reminders, setReminders] = useState<Reminder[]>([]);

  const [memoriesLoading, setMemoriesLoading] = useState(true);
  const [remindersLoading, setRemindersLoading] = useState(true);

  const [memoriesError, setMemoriesError] = useState("");
  const [remindersError, setRemindersError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadMemories() {
      try {
        const data = await getMemories();

        if (active) {
          setMemories(data);
        }
      } catch (error) {
        if (active) {
          setMemoriesError(
            error instanceof Error
              ? error.message
              : "Could not load memories.",
          );
        }
      } finally {
        if (active) {
          setMemoriesLoading(false);
        }
      }
    }

    async function loadReminders() {
      try {
        const data = await getReminders();

        if (active) {
          setReminders(data);
        }
      } catch (error) {
        if (active) {
          setRemindersError(
            error instanceof Error
              ? error.message
              : "Could not load reminders.",
          );
        }
      } finally {
        if (active) {
          setRemindersLoading(false);
        }
      }
    }

    void loadMemories();
    void loadReminders();

    return () => {
      active = false;
    };
  }, []);

  const pendingReminders = reminders
    .filter((reminder) => reminder.status === "pending")
    .sort(
      (a, b) =>
        new Date(a.due_at).getTime() -
        new Date(b.due_at).getTime(),
    );

  const recentMemories = [...memories]
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() -
        new Date(a.created_at).getTime(),
    )
    .slice(0, 3);

  return (
    <section className="space-y-6" aria-label="Dashboard summary">
      <div className="grid gap-4 sm:grid-cols-2">
        <article className="rounded-3xl border border-memora-line bg-white p-5 shadow-soft">
          <div className="flex items-center justify-between">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-memora-pale text-memora-green">
              <CalendarCheck size={21} />
            </div>

            <span className="text-xs text-memora-muted">
              Pending
            </span>
          </div>

          <p className="mt-5 text-sm text-memora-muted">
            Your reminders
          </p>

          <p className="mt-1 text-3xl font-semibold">
            {remindersLoading ? "—" : remindersError ? "—" : pendingReminders.length}
          </p>

          {remindersError ? (
            <p role="alert" className="mt-2 text-xs text-red-600">
              Could not load reminder count.
            </p>
          ) : null}

          <button
            type="button"
            onClick={() => onNavigate("reminders")}
            className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-memora-green hover:underline"
          >
            View reminders <ArrowRight size={15} />
          </button>
        </article>

        <article className="rounded-3xl border border-memora-line bg-white p-5 shadow-soft">
          <div className="flex items-center justify-between">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#f7eee4] text-[#9b7043]">
              <NotebookPen size={21} />
            </div>

            <span className="text-xs text-memora-muted">
              Saved
            </span>
          </div>

          <p className="mt-5 text-sm text-memora-muted">
            Your memories
          </p>

          <p className="mt-1 text-3xl font-semibold">
            {memoriesLoading ? "—" : memoriesError ? "—" : memories.length}
          </p>

          {memoriesError ? (
            <p role="alert" className="mt-2 text-xs text-red-600">
              Could not load memory count.
            </p>
          ) : null}

          <button
            type="button"
            onClick={() => onNavigate("memories")}
            className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-memora-green hover:underline"
          >
            View memories <ArrowRight size={15} />
          </button>
        </article>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <article className="rounded-3xl border border-memora-line bg-white p-5 shadow-soft">
          <div className="mb-4 flex items-center justify-between gap-3">
            <h2 className="text-base font-semibold">
              Upcoming reminders
            </h2>

            <button
              type="button"
              onClick={() => onNavigate("reminders")}
              className="text-xs font-semibold text-memora-green hover:underline"
            >
              View all
            </button>
          </div>

          {remindersLoading ? (
            <p className="flex items-center gap-2 text-sm text-memora-muted">
              <LoaderCircle size={15} className="animate-spin" />
              Loading reminders...
            </p>
          ) : remindersError ? (
            <p className="text-sm text-red-600">
              Unable to display reminders.
            </p>
          ) : pendingReminders.length === 0 ? (
            <p className="rounded-xl border border-dashed border-memora-line p-4 text-sm text-memora-muted">
              You have no pending reminders. Enjoy your day!
            </p>
          ) : (
            <div className="space-y-3">
              {pendingReminders.slice(0, 3).map((reminder) => {
                const overdue =
                  new Date(reminder.due_at).getTime() < Date.now();

                return (
                  <div
                    key={reminder.id}
                    className="rounded-xl border border-memora-line p-3"
                  >
                    <p className="break-words text-sm font-semibold">
                      {reminder.title}
                    </p>

                    <p className="mt-1 flex items-center gap-1.5 text-xs text-memora-muted">
                      <Clock size={13} />
                      {formatDueDate(reminder.due_at)}
                    </p>

                    {overdue ? (
                      <span className="mt-2 inline-block rounded-full bg-red-50 px-2.5 py-1 text-xs font-medium text-red-600">
                        Overdue
                      </span>
                    ) : null}
                  </div>
                );
              })}
            </div>
          )}
        </article>

        <article className="rounded-3xl border border-memora-line bg-white p-5 shadow-soft">
          <div className="mb-4 flex items-center justify-between gap-3">
            <h2 className="text-base font-semibold">
              Recently saved memories
            </h2>

            <button
              type="button"
              onClick={() => onNavigate("memories")}
              className="text-xs font-semibold text-memora-green hover:underline"
            >
              View all
            </button>
          </div>

          {memoriesLoading ? (
            <p className="flex items-center gap-2 text-sm text-memora-muted">
              <LoaderCircle size={15} className="animate-spin" />
              Loading memories...
            </p>
          ) : memoriesError ? (
            <p className="text-sm text-red-600">
              Unable to display memories.
            </p>
          ) : recentMemories.length === 0 ? (
            <p className="rounded-xl border border-dashed border-memora-line p-4 text-sm text-memora-muted">
              Your saved memories will appear here.
            </p>
          ) : (
            <div className="space-y-3">
              {recentMemories.map((memory) => (
                <div
                  key={memory.id}
                  className="rounded-xl border border-memora-line p-3"
                >
                  <p className="break-words text-sm font-semibold">
                    {memory.title}
                  </p>

                  <p className="mt-1 text-xs text-memora-muted">
                    Saved {formatDate(memory.created_at)}
                  </p>
                </div>
              ))}
            </div>
          )}
        </article>
      </div>
    </section>
  );
}

export default DashboardSummary;
