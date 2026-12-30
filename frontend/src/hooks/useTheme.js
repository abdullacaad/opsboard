import { useState } from "react";

export function useTheme() {
  const [theme, setTheme] = useState(document.documentElement.dataset.theme || "light");

  function toggle() {
    const next = theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try {
      localStorage.setItem("opsboard-theme", next);
    } catch {
      // Storage blocked: the choice lasts for this visit only.
    }
    setTheme(next);
  }

  return [theme, toggle];
}
