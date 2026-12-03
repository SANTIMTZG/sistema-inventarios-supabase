import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import { setSummaryLoader } from './api'
import './index.css'

function render(root: HTMLElement) {
  ReactDOM.createRoot(root).render(<React.StrictMode><App /></React.StrictMode>)
}

declare global {
  interface Window {
    mountInventoryDashboard: (host: HTMLElement, styles: string[], loader: (kind: "dashboard" | "requests" | "products", query?: string) => Promise<unknown>) => void;
  }
}

window.mountInventoryDashboard = (host, styles, loader) => {
  if (host.shadowRoot) return;
  setSummaryLoader(loader);
  const shadow = host.attachShadow({ mode: "open" });
  host.replaceChildren();
  const root = document.createElement("div");
  root.id = "figma-dashboard-root";
  for (const href of styles) {
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = href;
    shadow.append(link);
  }
  shadow.append(root);
  render(root);
};

const preview = document.getElementById("figma-preview-root");
if (preview) render(preview);
