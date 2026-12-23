
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import AuthScreen from "./AuthScreen";

import {
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
} from "firebase/auth";

vi.mock("firebase/auth", () => ({
  createUserWithEmailAndPassword: vi.fn(),
  signInWithEmailAndPassword: vi.fn(),
}));

vi.mock("../lib/firebase", () => ({
  auth: {},
}));

describe("AuthScreen", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    vi.mocked(signInWithEmailAndPassword).mockResolvedValue(
      {} as never,
    );

    vi.mocked(createUserWithEmailAndPassword).mockResolvedValue(
      {} as never,
    );
  });

  it("renders the sign-in screen", () => {
    render(<AuthScreen />);

    expect(
      screen.getByRole("heading", { name: "Welcome to memora" }),
    ).toBeInTheDocument();

    expect(
      screen.getByLabelText("Email address"),
    ).toBeInTheDocument();

    expect(
      screen.getByLabelText("Password"),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Sign in" }),
    ).toBeInTheDocument();
  });

  it("signs in using the entered email and password", async () => {
    const user = userEvent.setup();

    render(<AuthScreen />);

    await user.type(
      screen.getByLabelText("Email address"),
      "  test@example.com  ",
    );

    await user.type(
      screen.getByLabelText("Password"),
      "password123",
    );

    await user.click(
      screen.getByRole("button", { name: "Sign in" }),
    );

    await waitFor(() => {
      expect(signInWithEmailAndPassword).toHaveBeenCalledWith(
        {},
        "test@example.com",
        "password123",
      );
    });
  });

  it("shows an error for incorrect credentials", async () => {
    const user = userEvent.setup();

    vi.mocked(signInWithEmailAndPassword).mockRejectedValue({
      code: "auth/invalid-credential",
    });

    render(<AuthScreen />);

    await user.type(
      screen.getByLabelText("Email address"),
      "test@example.com",
    );

    await user.type(
      screen.getByLabelText("Password"),
      "wrongpassword",
    );

    await user.click(
      screen.getByRole("button", { name: "Sign in" }),
    );

    expect(
      await screen.findByRole("alert"),
    ).toHaveTextContent("Incorrect email or password.");
  });

  it("switches to registration mode", async () => {
    const user = userEvent.setup();

    render(<AuthScreen />);

    await user.click(
      screen.getByRole("button", { name: "Create account" }),
    );

    expect(
      screen.getByText("Create your personal account."),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Create account" }),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("button", { name: "Sign in" }),
    ).toBeInTheDocument();
  });

  it("registers a new account", async () => {
    const user = userEvent.setup();

    render(<AuthScreen />);

    await user.click(
      screen.getByRole("button", { name: "Create account" }),
    );

    await user.type(
      screen.getByLabelText("Email address"),
      "newuser@example.com",
    );

    await user.type(
      screen.getByLabelText("Password"),
      "strongpassword123",
    );

    await user.click(
      screen.getByRole("button", { name: "Create account" }),
    );

    await waitFor(() => {
      expect(createUserWithEmailAndPassword).toHaveBeenCalledWith(
        {},
        "newuser@example.com",
        "strongpassword123",
      );
    });
  });

  it("toggles password visibility", async () => {
    const user = userEvent.setup();

    render(<AuthScreen />);

    const passwordInput = screen.getByLabelText("Password");

    expect(passwordInput).toHaveAttribute("type", "password");

    await user.click(
      screen.getByRole("button", { name: "Show password" }),
    );

    expect(passwordInput).toHaveAttribute("type", "text");

    await user.click(
      screen.getByRole("button", { name: "Hide password" }),
    );

    expect(passwordInput).toHaveAttribute("type", "password");
  });
});
