
import { signOut } from "firebase/auth";
import { auth } from "./lib/firebase";
import { useAuth } from "./contexts/AuthContext";
import AuthScreen from "./components/AuthScreen";

import {
  Bell,
  CalendarCheck,
  Check,
  ChevronRight,
  Heart,
  Home,
  LogOut,
  MessageCircle,
  NotebookPen,
  Plus,
  ShieldCheck,
  Smile,
  Sparkles,
  Sun,
} from "lucide-react";

const navigation = [
  { label: "Overview", icon: Home, active: true },
  { label: "My memories", icon: NotebookPen, active: false },
  { label: "Reminders", icon: CalendarCheck, active: false },
  { label: "Mood check-in", icon: Smile, active: false },
];

function App() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-memora-canvas">
        <p className="text-sm text-memora-muted">
          Preparing your personal space...
        </p>
      </div>
    );
  }

  if (!user) {
    return <AuthScreen />;
  }

  return (
    <div className="min-h-screen bg-memora-canvas text-memora-ink">
      <header className="border-b border-memora-line bg-white/90">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 sm:px-8">
          <a
            className="flex items-center gap-3"
            href="/"
            aria-label="Memora home"
          >
            <span className="grid h-10 w-10 place-items-center rounded-2xl bg-memora-green text-white">
              <Heart size={21} strokeWidth={2.3} />
            </span>

            <span>
              <span className="block text-xl font-semibold tracking-tight">
                memora
              </span>
              <span className="block text-xs text-memora-muted">
                Everyday care, made simpler
              </span>
            </span>
          </a>

          <div className="flex items-center gap-3">
            <span className="hidden text-sm text-memora-muted sm:block">
              A gentle space for your day
            </span>

            <button
              className="rounded-full border border-memora-line p-2.5 text-memora-muted"
              aria-label="Notifications (not connected)"
              title="Notifications are not connected yet"
              type="button"
            >
              <Bell size={18} />
            </button>

            <div className="hidden max-w-48 truncate text-sm text-memora-muted sm:block">
              {user.email}
            </div>

            <button
              type="button"
              onClick={() => signOut(auth)}
              className="inline-flex items-center gap-2 rounded-xl border border-memora-line px-3 py-2 text-xs font-medium text-memora-ink transition hover:bg-memora-canvas"
              aria-label="Sign out"
              title="Sign out of Memora"
            >
              <LogOut size={15} />
              <span className="hidden sm:inline">Sign out</span>
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl gap-8 px-5 py-8 sm:px-8 lg:grid-cols-[220px_minmax(0,1fr)] lg:py-10">
        <aside>
          <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-[0.16em] text-memora-muted">
            Your space
          </p>

          <nav
            aria-label="Main navigation"
            className="flex gap-2 overflow-x-auto lg:flex-col"
          >
            {navigation.map(({ label, icon: Icon, active }) => (
              <a
                key={label}
                href="#"
                aria-current={active ? "page" : undefined}
                className={`flex shrink-0 items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${
                  active
                    ? "bg-memora-pale text-memora-green"
                    : "text-memora-muted hover:bg-white"
                }`}
              >
                <Icon size={18} />
                {label}
              </a>
            ))}
          </nav>

          <div className="mt-8 hidden rounded-2xl border border-memora-line bg-white p-4 lg:block">
            <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-xl bg-memora-pale text-memora-green">
              <ShieldCheck size={19} />
            </div>

            <p className="text-sm font-semibold">Your privacy matters</p>

            <p className="mt-1 text-xs leading-5 text-memora-muted">
              Caregiver sharing will be optional and permission-based.
            </p>
          </div>
        </aside>

        <main className="min-w-0">
          <section className="mb-8 flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
            <div>
              <div className="mb-3 inline-flex items-center gap-2 rounded-full bg-white px-3 py-1.5 text-xs font-medium text-memora-green shadow-sm">
                <Sun size={14} /> A fresh start
              </div>

              <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">
                Good day, welcome back.
              </h1>

              <p className="mt-2 max-w-xl text-sm leading-6 text-memora-muted sm:text-base">
                A little space to keep your thoughts, routines, and moments
                together.
              </p>
            </div>

            <button
              type="button"
              disabled
              title="Memory creation is coming soon"
              className="inline-flex cursor-not-allowed items-center justify-center gap-2 rounded-xl bg-memora-green px-4 py-3 text-sm font-semibold text-white opacity-70 shadow-sm"
            >
              <Plus size={17} /> Add a memory
            </button>
          </section>

          <section className="grid gap-4 md:grid-cols-2">
            <article className="rounded-3xl bg-white p-6 shadow-soft">
              <div className="mb-5 flex items-center justify-between">
                <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-memora-pale text-memora-green">
                  <CalendarCheck size={21} />
                </div>

                <span className="rounded-full bg-memora-canvas px-3 py-1 text-xs text-memora-muted">
                  Preview
                </span>
              </div>

              <h2 className="text-lg font-semibold">Your reminders</h2>

              <p className="mt-1 text-sm text-memora-muted">
                Your daily routine will feel easier with gentle reminders.
              </p>

              <div className="mt-5 rounded-2xl border border-dashed border-memora-line p-4 text-sm text-memora-muted">
                <span className="mb-2 flex items-center gap-2 font-medium text-memora-ink">
                  <Check size={16} className="text-memora-green" />
                  No reminders yet
                </span>

                Reminder creation will be available in a later milestone.
              </div>
            </article>

            <article className="rounded-3xl bg-white p-6 shadow-soft">
              <div className="mb-5 flex items-center justify-between">
                <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#f7eee4] text-[#9b7043]">
                  <NotebookPen size={21} />
                </div>

                <span className="rounded-full bg-memora-canvas px-3 py-1 text-xs text-memora-muted">
                  Preview
                </span>
              </div>

              <h2 className="text-lg font-semibold">Memory corner</h2>

              <p className="mt-1 text-sm text-memora-muted">
                Keep the little details you want to remember.
              </p>

              <div className="mt-5 rounded-2xl border border-dashed border-memora-line p-4 text-sm text-memora-muted">
                Your personal notes will live here. They are not being stored
                yet.
              </div>
            </article>

            <article className="rounded-3xl bg-white p-6 shadow-soft">
              <div className="mb-5 flex h-11 w-11 items-center justify-center rounded-2xl bg-[#f8e9e9] text-[#a45e62]">
                <Heart size={21} />
              </div>

              <h2 className="text-lg font-semibold">How are you feeling?</h2>

              <p className="mt-1 text-sm text-memora-muted">
                A small check-in, whenever you feel like it.
              </p>

              <div className="mt-5 flex gap-2">
                {["🙂", "😐", "😔"].map((mood) => (
                  <span
                    key={mood}
                    className="grid h-11 w-11 place-items-center rounded-xl border border-memora-line bg-memora-canvas text-xl"
                    aria-hidden="true"
                  >
                    {mood}
                  </span>
                ))}
              </div>

              <p className="mt-3 text-xs text-memora-muted">
                Mood check-ins are a planned feature, not active yet.
              </p>
            </article>

            <article className="rounded-3xl bg-memora-ink p-6 text-white shadow-soft">
              <div className="mb-5 flex h-11 w-11 items-center justify-center rounded-2xl bg-white/10 text-[#c7e4d4]">
                <Sparkles size={21} />
              </div>

              <h2 className="text-lg font-semibold">Your companion</h2>

              <p className="mt-1 text-sm leading-6 text-white/70">
                A friendly AI companion is planned to help with everyday
                conversation and organising thoughts.
              </p>

              <div className="mt-5 inline-flex items-center gap-2 text-sm font-medium text-[#c7e4d4]">
                Coming in a later milestone
                <ChevronRight size={16} />
              </div>
            </article>
          </section>

          <section className="mt-6 flex flex-col gap-3 rounded-2xl border border-memora-line bg-white px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-3">
              <MessageCircle
                size={19}
                className="mt-0.5 shrink-0 text-memora-green"
              />

              <div>
                <p className="text-sm font-semibold">
                  A note about this preview
                </p>

                <p className="mt-1 text-xs leading-5 text-memora-muted">
                  Your Firebase account authentication is connected. Personal
                  memories, reminders, AI chat, mood tracking, and notifications
                  are still under development.
                </p>
              </div>
            </div>

            <span className="shrink-0 self-start rounded-full bg-memora-pale px-3 py-1 text-xs font-semibold text-memora-green">
              MVP in progress
            </span>
          </section>
        </main>
      </div>
    </div>
  );
}

export default App;
