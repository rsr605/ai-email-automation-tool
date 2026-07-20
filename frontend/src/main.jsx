import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { HashRouter, Routes, Route, Navigate } from "react-router-dom";
import "./index.css";
import App from "./App.jsx";
import Inbox from "./pages/Inbox.jsx";
import EmailDetail from "./pages/EmailDetail.jsx";
import FollowUps from "./pages/FollowUps.jsx";
import Analytics from "./pages/Analytics.jsx";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <HashRouter>
      <Routes>
        <Route path="/" element={<App />}>
          <Route index element={<Inbox />} />
          <Route path="emails/:id" element={<EmailDetail />} />
          <Route path="follow-ups" element={<FollowUps />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </HashRouter>
  </StrictMode>
);
