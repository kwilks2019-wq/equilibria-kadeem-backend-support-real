// DailyRecoveryScreen.test.js
// React Native Testing Library test for the DailyRecoveryScreen.

import React from "react";
import { render, fireEvent, waitFor } from "@testing-library/react-native";
import DailyRecoveryScreen from "../DailyRecoveryScreen";

// Mock global.fetch
global.fetch = jest.fn();

describe("DailyRecoveryScreen", () => {
  beforeEach(() => {
    fetch.mockReset();
  });

  it("submits inputs and displays recovery results", async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        recovery_score: 8.5,
        recommendation: "Proceed with a heavy lifting day.",
        today_estimated_1rm: 275.42,
      }),
    });

    const { getByPlaceholderText, getByText, queryByTestId, findByTestId } =
      render(<DailyRecoveryScreen />);

    fireEvent.changeText(getByPlaceholderText("Sleep hours"), "7");
    fireEvent.changeText(getByPlaceholderText("Soreness (1–10)"), "3");
    fireEvent.changeText(getByPlaceholderText("Energy (1–10)"), "8");
    fireEvent.changeText(getByPlaceholderText("Last set weight"), "225");
    fireEvent.changeText(getByPlaceholderText("Last set reps"), "5");

    fireEvent.press(getByText("Evaluate Recovery"));

    expect(queryByTestId("loading-indicator")).toBeTruthy();

    const scoreNode = await findByTestId("recovery-score");
    const recNode = await findByTestId("recommendation");
    const oneRmNode = await findByTestId("today-1rm");

    expect(scoreNode.props.children.join(" ")).toContain("8.5");
    expect(recNode.props.children.join(" ")).toContain("heavy lifting");
    expect(oneRmNode.props.children.join(" ")).toContain("275.42");
  });
});
