import { Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { Navbar } from "./components/Navbar";
import { AuthPage } from "./pages/AuthPage";
import { DocumentsPage } from "./pages/DocumentsPage";
import { ChatPage } from "./pages/ChatPage";

function AppShell() {
  const { token } = useAuth();
  return (
    <div className="app-shell">
      {token && <Navbar />}
      <Routes>
        <Route path="/auth" element={token ? <Navigate to="/documents" replace /> : <AuthPage />} />
        <Route
          path="/documents"
          element={<ProtectedRoute><DocumentsPage /></ProtectedRoute>}
        />
        <Route
          path="/chat"
          element={<ProtectedRoute><ChatPage /></ProtectedRoute>}
        />
        <Route path="*" element={<Navigate to={token ? "/documents" : "/auth"} replace />} />
      </Routes>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppShell />
    </AuthProvider>
  );
}
