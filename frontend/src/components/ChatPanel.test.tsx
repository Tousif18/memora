
import { beforeEach, describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import ChatPanel from "./ChatPanel";

import {
  createConversation,
  deleteConversation,
  getConversation,
  getConversations,
  sendChatMessage,
} from "../lib/api";

vi.mock("../lib/api", () => ({
  createConversation: vi.fn(),
  deleteConversation: vi.fn(),
  getConversation: vi.fn(),
  getConversations: vi.fn(),
  sendChatMessage: vi.fn(),
}));

const sampleConversation = {
  id: "chat-1",
  title: "My first conversation",
  created_at: "2026-12-20T10:00:00Z",
  updated_at: "2026-12-20T10:00:00Z",
  message_count: 0,
};

const sampleUserMessage = {
  id: "message-1",
  role: "user" as const,
  content: "I had a wonderful day.",
  created_at: "2026-12-20T10:01:00Z",
};

const sampleAssistantMessage = {
  id: "message-2",
  role: "assistant" as const,
  content: "That sounds lovely! Tell me more.",
  created_at: "2026-12-20T10:01:05Z",
};

describe("ChatPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();

    vi.mocked(getConversations).mockResolvedValue([]);
    vi.mocked(createConversation).mockResolvedValue(sampleConversation);
    vi.mocked(getConversation).mockResolvedValue({
      ...sampleConversation,
      messages: [],
    });
    vi.mocked(sendChatMessage).mockResolvedValue({
      user_message: sampleUserMessage,
      assistant_message: sampleAssistantMessage,
    });
    vi.mocked(deleteConversation).mockResolvedValue(undefined);

    vi.spyOn(window, "confirm").mockReturnValue(true);
  });

  it("loads and displays existing conversations", async () => {
    vi.mocked(getConversations).mockResolvedValue([
      sampleConversation,
    ]);

    render(<ChatPanel />);

    expect(
      await screen.findByText("My first conversation"),
    ).toBeInTheDocument();

    expect(getConversations).toHaveBeenCalledTimes(1);
  });

  it("creates a new conversation", async () => {
    const user = userEvent.setup();

    render(<ChatPanel />);

    await user.click(
      screen.getByRole("button", { name: "Start chatting" }),
    );

    await waitFor(() => {
      expect(createConversation).toHaveBeenCalledTimes(1);
    });

    expect(
      await screen.findByText("Hello! I'm Memora."),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("textbox", { name: "Message to Memora" }),
    ).toBeEnabled();
  });

  it("sends a message and displays the assistant response", async () => {
    const user = userEvent.setup();

    render(<ChatPanel />);

    await user.click(
      screen.getByRole("button", { name: "Start chatting" }),
    );

    await screen.findByText("Hello! I'm Memora.");

    const messageInput = screen.getByRole("textbox", {
      name: "Message to Memora",
    });

    await user.type(messageInput, "I had a wonderful day.");

    await user.click(
      screen.getByRole("button", { name: "Send message" }),
    );

    await waitFor(() => {
      expect(sendChatMessage).toHaveBeenCalledWith(
        "chat-1",
        "I had a wonderful day.",
      );
    });

    expect(
      await screen.findByText("That sounds lovely! Tell me more."),
    ).toBeInTheDocument();

    expect(
      screen.getByText("I had a wonderful day."),
    ).toBeInTheDocument();
  });

  it("displays an error and preserves the message when sending fails", async () => {
    const user = userEvent.setup();

    vi.mocked(sendChatMessage).mockRejectedValue(
      new Error("Unable to reach the AI service."),
    );

    render(<ChatPanel />);

    await user.click(
      screen.getByRole("button", { name: "Start chatting" }),
    );

    await screen.findByText("Hello! I'm Memora.");

    const messageInput = screen.getByRole("textbox", {
      name: "Message to Memora",
    });

    await user.type(messageInput, "Please help me.");

    await user.click(
      screen.getByRole("button", { name: "Send message" }),
    );

    expect(
      await screen.findByRole("alert"),
    ).toHaveTextContent("Unable to reach the AI service.");

    expect(messageInput).toHaveValue("Please help me.");
  });

  it("deletes a conversation after confirmation", async () => {
    const user = userEvent.setup();

    vi.mocked(getConversations).mockResolvedValue([
      sampleConversation,
    ]);

    render(<ChatPanel />);

    await screen.findByText("My first conversation");

    await user.click(
      screen.getByRole("button", {
        name: "Delete My first conversation",
      }),
    );

    await waitFor(() => {
      expect(deleteConversation).toHaveBeenCalledWith("chat-1");
    });

    expect(
      screen.queryByText("My first conversation"),
    ).not.toBeInTheDocument();

    expect(window.confirm).toHaveBeenCalled();
  });
});
