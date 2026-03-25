import { render, screen } from "@testing-library/react";
import App from "./App";

test("renders calculator heading and clear button", () => {
  render(<App />);
  const headingElement = screen.getByText(/calculator/i);
  const clearButton = screen.getByRole("button", { name: "C" });

  expect(headingElement).toBeInTheDocument();
  expect(clearButton).toBeInTheDocument();
});
