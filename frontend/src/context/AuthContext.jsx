import { createContext, useContext, useState, useCallback } from "react";
import { api } from "../api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("funddocs_token") || null);
  const [email, setEmail] = useState(() => localStorage.getItem("funddocs_email") || null);

  const login = useCallback(async (emailInput, password) => {
    const data = await api.login(emailInput, password);
    localStorage.setItem("funddocs_token", data.access_token);
    localStorage.setItem("funddocs_email", emailInput);
    setToken(data.access_token);
    setEmail(emailInput);
  }, []);

  const signup = useCallback(async (emailInput, password) => {
    const data = await api.signup(emailInput, password);
    localStorage.setItem("funddocs_token", data.access_token);
    localStorage.setItem("funddocs_email", emailInput);
    setToken(data.access_token);
    setEmail(emailInput);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem("funddocs_token");
    localStorage.removeItem("funddocs_email");
    setToken(null);
    setEmail(null);
  }, []);

  return (
    <AuthContext.Provider value={{ token, email, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
