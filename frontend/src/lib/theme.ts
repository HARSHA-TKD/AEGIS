export const accents = [
  { id: "orange", name: "Burp orange", color: "#b45309", rgb: "180,83,9", second: "#356f9e" },
  { id: "blue", name: "Port blue", color: "#356f9e", rgb: "53,111,158", second: "#6f8fb5" },
  { id: "graphite", name: "Graphite", color: "#4b5563", rgb: "75,85,99", second: "#7b8794" },
  { id: "teal", name: "Signal teal", color: "#0d7f6e", rgb: "13,127,110", second: "#3f8f9c" },
] as const;

export type AccentId = (typeof accents)[number]["id"];
export type ThemeId = "light" | "dark";

type Palette = Record<string, string>;

const DEFAULT_ACCENT: AccentId = "orange";
const ACCENT_KEY = "aegis-accent";
const THEME_KEY = "aegis-theme";

const palettes: Record<AccentId, Record<ThemeId, Palette>> = {
  orange: {
    light: {
      "--bg": "#f2ece1",
      "--bg-deep": "#e9e0d1",
      "--surface": "#faf5ec",
      "--surface-2": "#f6efe3",
      "--surface-3": "#ece2d2",
      "--ink": "#2a241c",
      "--ink-2": "#4a4134",
      "--ink-soft": "#3b3429",
      "--muted": "#7b6f5f",
      "--muted-2": "#948876",
      "--faint": "#8b7f6e",
      "--line": "#ded2bf",
      "--line-soft": "#e9dfce",
      "--line-strong": "#cbbca5",
      "--accent": "#c66a43",
      "--accent-rgb": "198,106,67",
      "--accent-strong": "#a85232",
      "--accent-2": "#a85738",
      "--on-accent": "#f7efe1",
      "--info": "#7b6f5f",
      "--purple": "#7c5bb0",
      "--neo-dark": "#d8cbb7",
      "--neo-light": "#faf5ec",
    },
    dark: {
      "--bg": "#211c16",
      "--bg-deep": "#17130e",
      "--surface": "#2b241c",
      "--surface-2": "#342c22",
      "--surface-3": "#3f3529",
      "--ink": "#fff6e9",
      "--ink-2": "#eee1cf",
      "--ink-soft": "#f2e6d5",
      "--muted": "#cdbda6",
      "--muted-2": "#b4a287",
      "--faint": "#aa987e",
      "--line": "#554735",
      "--line-soft": "#43392c",
      "--line-strong": "#6e5b44",
      "--accent": "#e89466",
      "--accent-rgb": "232,148,102",
      "--accent-strong": "#f0a47a",
      "--accent-2": "#d98b63",
      "--on-accent": "#1c120a",
      "--info": "#cdbda6",
      "--purple": "#c4a7e8",
      "--neo-dark": "#554735",
      "--neo-light": "#2b241c",
    },
  },
  blue: {
    light: {
      "--bg": "#eaf1f7",
      "--bg-deep": "#dbe8f2",
      "--surface": "#f7fbff",
      "--surface-2": "#eef5fb",
      "--surface-3": "#dfeaf4",
      "--ink": "#172838",
      "--ink-2": "#2f4c67",
      "--ink-soft": "#26435e",
      "--muted": "#5d748a",
      "--muted-2": "#7a90a4",
      "--faint": "#6d8499",
      "--line": "#c3d7e8",
      "--line-soft": "#d9e8f4",
      "--line-strong": "#9fbcd2",
      "--accent": "#356f9e",
      "--accent-rgb": "53,111,158",
      "--accent-strong": "#2b5a82",
      "--accent-2": "#6f8fb5",
      "--on-accent": "#f3f9ff",
      "--info": "#5d748a",
      "--purple": "#7c5bb0",
      "--neo-dark": "#b7cedf",
      "--neo-light": "#f7fbff",
    },
    dark: {
      "--bg": "#141d26",
      "--bg-deep": "#0e151d",
      "--surface": "#1d2a35",
      "--surface-2": "#243443",
      "--surface-3": "#2c4153",
      "--ink": "#f0f7ff",
      "--ink-2": "#d8e7f5",
      "--ink-soft": "#e5f0fa",
      "--muted": "#b8c9d9",
      "--muted-2": "#98afc2",
      "--faint": "#a2b7c8",
      "--line": "#3c566b",
      "--line-soft": "#2d4152",
      "--line-strong": "#58778f",
      "--accent": "#6ea8d6",
      "--accent-rgb": "110,168,214",
      "--accent-strong": "#8fc2e6",
      "--accent-2": "#8fb9d9",
      "--on-accent": "#07131e",
      "--info": "#b8c9d9",
      "--purple": "#bba7e8",
      "--neo-dark": "#3c566b",
      "--neo-light": "#1d2a35",
    },
  },
  graphite: {
    light: {
      "--bg": "#efefef",
      "--bg-deep": "#e3e3e4",
      "--surface": "#fafafa",
      "--surface-2": "#f2f2f3",
      "--surface-3": "#e6e6e8",
      "--ink": "#202124",
      "--ink-2": "#3f4145",
      "--ink-soft": "#34363a",
      "--muted": "#6f7278",
      "--muted-2": "#8a8d93",
      "--faint": "#7d8086",
      "--line": "#d6d7da",
      "--line-soft": "#e6e6e8",
      "--line-strong": "#b8bac0",
      "--accent": "#4b5563",
      "--accent-rgb": "75,85,99",
      "--accent-strong": "#374151",
      "--accent-2": "#7b8794",
      "--on-accent": "#f8fafc",
      "--info": "#6f7278",
      "--purple": "#7c5bb0",
      "--neo-dark": "#ccccd0",
      "--neo-light": "#fafafa",
    },
    dark: {
      "--bg": "#191a1c",
      "--bg-deep": "#111214",
      "--surface": "#232528",
      "--surface-2": "#2b2e32",
      "--surface-3": "#35393e",
      "--ink": "#f5f6f7",
      "--ink-2": "#dfe1e4",
      "--ink-soft": "#eceeef",
      "--muted": "#b9bdc4",
      "--muted-2": "#9ca1a9",
      "--faint": "#a9aeb6",
      "--line": "#454950",
      "--line-soft": "#34383d",
      "--line-strong": "#626871",
      "--accent": "#aab3c0",
      "--accent-rgb": "170,179,192",
      "--accent-strong": "#c8d0da",
      "--accent-2": "#c3cad3",
      "--on-accent": "#111318",
      "--info": "#b9bdc4",
      "--purple": "#bba7e8",
      "--neo-dark": "#454950",
      "--neo-light": "#232528",
    },
  },
  teal: {
    light: {
      "--bg": "#e9f3f1",
      "--bg-deep": "#d8e9e5",
      "--surface": "#f6fbfa",
      "--surface-2": "#edf7f4",
      "--surface-3": "#ddede9",
      "--ink": "#122b27",
      "--ink-2": "#2a4e48",
      "--ink-soft": "#21423c",
      "--muted": "#5b7d76",
      "--muted-2": "#78968f",
      "--faint": "#698b83",
      "--line": "#c1ded8",
      "--line-soft": "#d6ebe6",
      "--line-strong": "#9bc8bf",
      "--accent": "#0d7f6e",
      "--accent-rgb": "13,127,110",
      "--accent-strong": "#0a6356",
      "--accent-2": "#3f8f9c",
      "--on-accent": "#f0fbfa",
      "--info": "#5b7d76",
      "--purple": "#7c5bb0",
      "--neo-dark": "#b0d3cc",
      "--neo-light": "#f6fbfa",
    },
    dark: {
      "--bg": "#101e1c",
      "--bg-deep": "#0a1513",
      "--surface": "#182a27",
      "--surface-2": "#203632",
      "--surface-3": "#28443f",
      "--ink": "#f0fbf8",
      "--ink-2": "#d5e9e4",
      "--ink-soft": "#e3f3ee",
      "--muted": "#aecdc6",
      "--muted-2": "#8eaea6",
      "--faint": "#9bbdb5",
      "--line": "#34544e",
      "--line-soft": "#273f3a",
      "--line-strong": "#4d746c",
      "--accent": "#4fc9ae",
      "--accent-rgb": "79,201,174",
      "--accent-strong": "#7bddc4",
      "--accent-2": "#68b8bd",
      "--on-accent": "#071815",
      "--info": "#aecdc6",
      "--purple": "#bba7e8",
      "--neo-dark": "#34544e",
      "--neo-light": "#182a27",
    },
  },
};

export function currentTheme(): ThemeId {
  return document.documentElement.dataset.theme === "dark" ? "dark" : "light";
}

export function currentAccent(): AccentId {
  const selected = document.documentElement.dataset.accent;
  if (accents.some((entry) => entry.id === selected)) return selected as AccentId;
  try {
    const stored = localStorage.getItem(ACCENT_KEY);
    if (accents.some((entry) => entry.id === stored)) return stored as AccentId;
  } catch {
    return DEFAULT_ACCENT;
  }
  return DEFAULT_ACCENT;
}

export function applyAccent(id: AccentId, persist = true) {
  const selected = accents.find((entry) => entry.id === id) ?? accents[0];
  const palette = palettes[selected.id][currentTheme()];
  for (const [name, value] of Object.entries(palette)) {
    document.documentElement.style.setProperty(name, value);
  }
  document.documentElement.dataset.accent = selected.id;
  if (!persist) return;
  try {
    localStorage.setItem(ACCENT_KEY, selected.id);
  } catch {
    return;
  }
}

export function applyTheme(theme: ThemeId) {
  document.documentElement.dataset.theme = theme;
  document.documentElement.style.colorScheme = theme;
  applyAccent(currentAccent(), false);
  try {
    localStorage.setItem(THEME_KEY, theme);
  } catch {
    return;
  }
}

export function applyStoredTheme() {
  let stored: string | null = null;
  try {
    stored = localStorage.getItem(THEME_KEY);
  } catch {
    stored = null;
  }
  applyTheme(stored === "dark" ? "dark" : "light");
}

export function applyStoredAccent() {
  applyAccent(currentAccent(), false);
}
