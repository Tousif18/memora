
import { useState, type FormEvent } from "react";
import {
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
} from "firebase/auth";
import { Heart, Eye, EyeOff, LoaderCircle } from "lucide-react";
import { auth } from "../lib/firebase";

export default function AuthScreen() {
  const [isRegistering, setIsRegistering] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      if (isRegistering) {
        await createUserWithEmailAndPassword(auth, email.trim(), password);
      } else {
        await signInWithEmailAndPassword(auth, email.trim(), password);
      }
    } catch (err: unknown) {
      const code =
        typeof err === "object" && err !== null && "code" in err
          ? String(err.code)
          : "";

      const messages: Record<string, string> = {
        "auth/invalid-email": "Please enter a valid email address.",
        "auth/user-not-found": "No account found with this email.",
        "auth/wrong-password": "Incorrect email or password.",
        "auth/invalid-credential": "Incorrect email or password.",
        "auth/email-already-in-use": "An account already exists with this email.",
        "auth/weak-password": "Please use a stronger password.",
        "auth/too-many-requests": "Too many attempts. Please try again later.",
        "auth/network-request-failed": "Network error. Check your connection.",
      };

      setError(messages[code] ?? "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-memora-canvas px-5 py-10">
      <section className="w-full max-w-md rounded-3xl border border-memora-line bg-white p-7 shadow-soft sm:p-9">
        <div className="mb-8 text-center">
          <div className="mx-auto mb-4 grid h-14 w-14 place-items-center rounded-2xl bg-memora-green text-white">
            <Heart size={27} />
          </div>

          <h1 className="text-2xl font-semibold tracking-tight text-memora-ink">
            Welcome to memora
          </h1>

          <p className="mt-2 text-sm text-memora-muted">
            {isRegistering
              ? "Create your personal account."
              : "Sign in to your personal care space."}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label htmlFor="email" className="mb-2 block text-sm font-medium text-memora-ink">
              Email address
            </label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              className="w-full rounded-xl border border-memora-line px-4 py-3 text-sm outline-none focus:border-memora-green focus:ring-2 focus:ring-memora-green/10"
              placeholder="you@example.com"
            />
          </div>

          <div>
            <label htmlFor="password" className="mb-2 block text-sm font-medium text-memora-ink">
              Password
            </label>

            <div className="relative">
              <input
                id="password"
                type={showPassword ? "text" : "password"}
                autoComplete={isRegistering ? "new-password" : "current-password"}
                required
                minLength={6}
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                className="w-full rounded-xl border border-memora-line px-4 py-3 pr-12 text-sm outline-none focus:border-memora-green focus:ring-2 focus:ring-memora-green/10"
                placeholder="Enter your password"
              />

              <button
                type="button"
                onClick={() => setShowPassword((current) => !current)}
                aria-label={showPassword ? "Hide password" : "Show password"}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-memora-muted"
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
          </div>

          {error && (
            <p role="alert" className="rounded-xl bg-red-50 px-4 py-3 text-sm text-red-700">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-memora-green px-4 py-3 text-sm font-semibold text-white transition hover:bg-[#265a49] disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading && <LoaderCircle size={17} className="animate-spin" />}
            {loading
              ? "Please wait..."
              : isRegistering
                ? "Create account"
                : "Sign in"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-memora-muted">
          {isRegistering ? "Already have an account?" : "New to Memora?"}{" "}
          <button
            type="button"
            onClick={() => {
              setIsRegistering((current) => !current);
              setError("");
            }}
            className="font-semibold text-memora-green hover:underline"
          >
            {isRegistering ? "Sign in" : "Create account"}
          </button>
        </p>

        <p className="mt-7 text-center text-xs leading-5 text-memora-muted">
          Your account is private. Caregiver access will require your explicit permission.
        </p>
      </section>
    </main>
  );
}
