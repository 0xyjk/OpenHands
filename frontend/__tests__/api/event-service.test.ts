import { afterEach, beforeEach, describe, expect, it, Mock, vi } from "vitest";
import axios from "axios";

import EventService from "#/api/event-service/event-service.api";

const { mockGet } = vi.hoisted(() => ({ mockGet: vi.fn() }));

vi.mock("#/api/open-hands-axios", () => ({
  openHands: { get: mockGet },
}));

vi.mock("axios");

describe("EventService.searchEventsV1", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.resetAllMocks();
  });

  it("uses the runtime REST endpoint when a conversation URL is provided", async () => {
    (axios.get as Mock).mockResolvedValue({
      data: { items: [{ id: "evt-1" }] },
    });
    const protocol = window.location.protocol === "https:" ? "https" : "http";

    const events = await EventService.searchEventsV1(
      "conv-123",
      100,
      "https://claw-staging.alt.technology/dash/bright-lynx-18/runtime/60697/api/conversations/conv-123",
      "session-key-123",
    );

    expect(events).toEqual([{ id: "evt-1" }]);
    expect(axios.get).toHaveBeenCalledTimes(1);
    const [url, config] = (axios.get as Mock).mock.calls[0];
    expect(url).toBe(
      `${protocol}://claw-staging.alt.technology/dash/bright-lynx-18/runtime/60697/api/conversations/conv-123/events/search`,
    );
    expect(config.params).toEqual({ limit: 100 });
    expect(config.headers).toMatchObject({
      "X-Session-API-Key": "session-key-123",
    });
    expect(mockGet).not.toHaveBeenCalled();
  });
});
