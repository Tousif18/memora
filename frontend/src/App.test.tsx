import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import App from "./App";

describe("Memora preview", () => {
  it("renders the overview and prototype status", () => {
    render(<App />);

    expect(screen.getByRole("heading", { name: /good day, welcome back/i })).toBeInTheDocument();
    expect(screen.getByText(/this is an interface prototype/i)).toBeInTheDocument();
    expect(screen.getByText("Prototype")).toBeInTheDocument();
  });

  it("shows the planned core areas", () => {
    render(<App />);

    expect(screen.getByRole("heading", { name: "Your reminders" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Memory corner" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Your companion" })).toBeInTheDocument();
  });
});