
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import ReminderPanel from "./ReminderPanel";

import {
  createReminder,
  deleteReminder,
  getReminders,
  updateReminder,
} from "../lib/api";

vi.mock("../lib/api", () => ({
  createReminder: vi.fn(),
  deleteReminder: vi.fn(),
  getReminders: vi.fn(),
  updateReminder: vi.fn(),
}));

const sampleReminder = {
  id: "reminder-1",
  title: "Take evening medicine",
  description: "After dinner",
  due_at: "2027-01-15T18:00:00Z",
  status: "pending" as const,
  created_at: "2026-12-20T10:00:00Z",
  updated_at: "2026-12-20T10:00:00Z",
};

describe("ReminderPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    vi.mocked(getReminders).mockResolvedValue([]);
    vi.mocked(createReminder).mockResolvedValue(sampleReminder);
    vi.mocked(updateReminder).mockResolvedValue({
      ...sampleReminder,
      status: "completed",
    });
    vi.mocked(deleteReminder).mockResolvedValue(undefined);

    vi.spyOn(window, "confirm").mockReturnValue(true);
  });

  it("loads and displays existing reminders", async () => {
    vi.mocked(getReminders).mockResolvedValue([sampleReminder]);

    render(<ReminderPanel />);

    expect(
      await screen.findByText("Take evening medicine"),
    ).toBeInTheDocument();

    expect(screen.getByText("After dinner")).toBeInTheDocument();
    expect(screen.getByText("1 pending")).toBeInTheDocument();

    expect(getReminders).toHaveBeenCalledTimes(1);
  });

  it("creates a reminder with the entered details", async () => {
    const user = userEvent.setup();

    render(<ReminderPanel />);

    const titleInput = screen.getByPlaceholderText(
      "What would you like to remember?",
    );

    const descriptionInput = screen.getByPlaceholderText(
      "Add a little more detail (optional)",
    );

    const dateInput = screen.getByLabelText("Date and time");

    await user.type(titleInput, "Call my family");

    await user.type(
      descriptionInput,
      "Call them in the evening",
    );

    await user.clear(dateInput);

    await user.type(
      dateInput,
      "2027-01-15T18:00",
    );

    await user.click(
      screen.getByRole("button", { name: "Add reminder" }),
    );

    await waitFor(() => {
      expect(createReminder).toHaveBeenCalledWith({
        title: "Call my family",
        description: "Call them in the evening",
        due_at: new Date("2027-01-15T18:00").toISOString(),
      });
    });

    expect(
      await screen.findByText("Reminder created successfully."),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Take evening medicine"),
    ).toBeInTheDocument();
  });

  it("marks a pending reminder as completed", async () => {
    const user = userEvent.setup();

    vi.mocked(getReminders).mockResolvedValue([sampleReminder]);

    render(<ReminderPanel />);

    await screen.findByText("Take evening medicine");

    await user.click(
      screen.getByRole("button", { name: "Complete" }),
    );

    await waitFor(() => {
      expect(updateReminder).toHaveBeenCalledWith(
        "reminder-1",
        { status: "completed" },
      );
    });

    expect(
      await screen.findByText("Reminder marked as completed."),
    ).toBeInTheDocument();

    expect(screen.getByText("Completed")).toBeInTheDocument();
  });

  it("dismisses a pending reminder", async () => {
    const user = userEvent.setup();

    vi.mocked(getReminders).mockResolvedValue([sampleReminder]);

    vi.mocked(updateReminder).mockResolvedValue({
      ...sampleReminder,
      status: "dismissed",
    });

    render(<ReminderPanel />);

    await screen.findByText("Take evening medicine");

    await user.click(
      screen.getByRole("button", { name: "Dismiss" }),
    );

    await waitFor(() => {
      expect(updateReminder).toHaveBeenCalledWith(
        "reminder-1",
        { status: "dismissed" },
      );
    });

    expect(
      await screen.findByText("Reminder dismissed."),
    ).toBeInTheDocument();

    expect(screen.getByText("Dismissed")).toBeInTheDocument();
  });

  it("deletes a reminder after confirmation", async () => {
    const user = userEvent.setup();

    vi.mocked(getReminders).mockResolvedValue([sampleReminder]);

    render(<ReminderPanel />);

    await screen.findByText("Take evening medicine");

    await user.click(
      screen.getByRole("button", { name: "Delete" }),
    );

    await waitFor(() => {
      expect(deleteReminder).toHaveBeenCalledWith("reminder-1");
    });

    expect(window.confirm).toHaveBeenCalledWith(
      'Are you sure you want to delete "Take evening medicine"?',
    );

    expect(
      await screen.findByText("Reminder deleted successfully."),
    ).toBeInTheDocument();

    expect(
      screen.queryByText("Take evening medicine"),
    ).not.toBeInTheDocument();
  });

  it("displays an error when reminders cannot be loaded", async () => {
    vi.mocked(getReminders).mockRejectedValue(
      new Error("Unable to load reminders from the server."),
    );

    render(<ReminderPanel />);

    expect(
      await screen.findByRole("alert"),
    ).toHaveTextContent(
      "Unable to load reminders from the server.",
    );
  });
});
