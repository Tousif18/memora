
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import MemoryPanel from "./MemoryPanel";

import {
  getMemories,
  createMemory,
  updateMemory,
  deleteMemory,
} from "../lib/api";

vi.mock("../lib/api", () => ({
  getMemories: vi.fn(),
  createMemory: vi.fn(),
  updateMemory: vi.fn(),
  deleteMemory: vi.fn(),
}));

const sampleMemory = {
  id: "memory-1",
  title: "Family birthday",
  content: "My granddaughter's birthday is in March.",
  created_at: "2026-12-20T10:00:00Z",
  updated_at: "2026-12-20T10:00:00Z",
};

describe("MemoryPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    vi.mocked(getMemories).mockResolvedValue([]);
    vi.mocked(createMemory).mockResolvedValue(sampleMemory);
    vi.mocked(updateMemory).mockResolvedValue({
      ...sampleMemory,
      title: "Updated birthday",
      content: "Updated memory content.",
    });
    vi.mocked(deleteMemory).mockResolvedValue(undefined);

    vi.spyOn(window, "confirm").mockReturnValue(true);
  });

  it("loads and displays saved memories", async () => {
    vi.mocked(getMemories).mockResolvedValue([sampleMemory]);

    render(<MemoryPanel />);

    expect(
      await screen.findByText("Family birthday"),
    ).toBeInTheDocument();

    expect(
      screen.getByText("My granddaughter's birthday is in March."),
    ).toBeInTheDocument();

    expect(getMemories).toHaveBeenCalledTimes(1);
  });

  it("creates a new memory", async () => {
    const user = userEvent.setup();

    render(<MemoryPanel />);

    await user.type(
      screen.getByPlaceholderText("Memory title"),
      "Favourite place",
    );

    await user.type(
      screen.getByPlaceholderText(
        "Write something you want to remember...",
      ),
      "I enjoy visiting the botanical garden.",
    );

    await user.click(
      screen.getByRole("button", { name: "Save memory" }),
    );

    await waitFor(() => {
      expect(createMemory).toHaveBeenCalledWith({
        title: "Favourite place",
        content: "I enjoy visiting the botanical garden.",
      });
    });

    expect(
      await screen.findByText("Memory saved successfully."),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Family birthday"),
    ).toBeInTheDocument();
  });

  it("updates an existing memory", async () => {
    const user = userEvent.setup();

    vi.mocked(getMemories).mockResolvedValue([sampleMemory]);

    render(<MemoryPanel />);

    await screen.findByText("Family birthday");

    await user.click(
      screen.getByRole("button", { name: "Edit" }),
    );

    await user.clear(
      screen.getByRole("textbox", { name: "Edit memory title" }),
    );

    await user.type(
      screen.getByRole("textbox", { name: "Edit memory title" }),
      "Updated birthday",
    );

    await user.clear(
      screen.getByRole("textbox", { name: "Edit memory content" }),
    );

    await user.type(
      screen.getByRole("textbox", { name: "Edit memory content" }),
      "Updated memory content.",
    );

    await user.click(
      screen.getByRole("button", { name: "Save changes" }),
    );

    await waitFor(() => {
      expect(updateMemory).toHaveBeenCalledWith("memory-1", {
        title: "Updated birthday",
        content: "Updated memory content.",
      });
    });

    expect(
      await screen.findByText("Memory updated successfully."),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Updated birthday"),
    ).toBeInTheDocument();
  });

  it("deletes a memory after confirmation", async () => {
    const user = userEvent.setup();

    vi.mocked(getMemories).mockResolvedValue([sampleMemory]);

    render(<MemoryPanel />);

    await screen.findByText("Family birthday");

    await user.click(
      screen.getByRole("button", { name: "Delete" }),
    );

    await waitFor(() => {
      expect(deleteMemory).toHaveBeenCalledWith("memory-1");
    });

    expect(
      await screen.findByText("Memory deleted successfully."),
    ).toBeInTheDocument();

    expect(
      screen.queryByText("Family birthday"),
    ).not.toBeInTheDocument();
  });

  it("displays an error when memories cannot be loaded", async () => {
    vi.mocked(getMemories).mockRejectedValue(
      new Error("Unable to connect to the server."),
    );

    render(<MemoryPanel />);

    expect(
      await screen.findByRole("alert"),
    ).toHaveTextContent("Unable to connect to the server.");
  });
});
