import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ThemeProvider } from "@mui/material/styles";
import CssBaseline from "@mui/material/CssBaseline";
import App from "./App";
import theme from "./theme/theme";
import "./index.css";

// Create a client for React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

/*
  Start MSW in development so the frontend can call mocked endpoints
  (this lets you build UI before backend exists).
  Set VITE_USE_MOCK=true to enable MSW, otherwise it will be disabled.
*/
async function enableMocking() {
  const useMock = import.meta.env.VITE_USE_MOCK === "true";

  if (!import.meta.env.DEV || !useMock) {
    console.log("MSW disabled - using real backend");
    return;
  }

  try {
    const { worker } = await import("./mocks/browser");
    await worker.start({
      onUnhandledRequest: "bypass",
    });
    console.log("MSW started (dev)");
  } catch (error) {
    console.error("Failed to start MSW:", error);
  }
}

enableMocking()
  .then(() => {
    const rootElement = document.getElementById("root");
    if (!rootElement) {
      console.error("Root element not found");
      return;
    }

    ReactDOM.createRoot(rootElement).render(
      <React.StrictMode>
        <QueryClientProvider client={queryClient}>
          <BrowserRouter>
            <ThemeProvider theme={theme}>
              <CssBaseline />
              <App />
            </ThemeProvider>
          </BrowserRouter>
        </QueryClientProvider>
      </React.StrictMode>
    );
  })
  .catch((error) => {
    console.error("Failed to initialize app:", error);
  });
