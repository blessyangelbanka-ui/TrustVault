
import {
  createContext,
  useContext,
  useState,
  useEffect
} from "react";

import {
  apiRequest,
  setCsrfToken
} from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function restoreSession() {
      try {
        const result = await apiRequest("/auth/me");
        const profile = result.user || result;

        setUser(profile);

        // Restore CSRF token if the backend returns one.
        if (result.csrf_token) {
          setCsrfToken(result.csrf_token);
        }
      } catch {
        setUser(null);
        setCsrfToken(null);
      } finally {
        setLoading(false);
      }
    }

    restoreSession();
  }, []);

  async function login(email, password) {
    setLoading(true);

    try {
      const result = await apiRequest("/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });

      setCsrfToken(result.csrf_token);
      setUser(result.user);
      return result;
    } finally {
      setLoading(false);
    }
  }

  async function signup(name, email, password) {
    setLoading(true);

    try {
      const result = await apiRequest("/auth/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, password })
      });

      setCsrfToken(result.csrf_token);
      setUser(result.user);
      return result;
    } finally {
      setLoading(false);
    }
  }

  async function loadProfile() {
    try {
      const result = await apiRequest("/auth/me");
      const profile = result.user || result;

      setUser(profile);

      if (result.csrf_token) {
        setCsrfToken(result.csrf_token);
      }

      return profile;
    } catch {
      setUser(null);
      return null;
    }
  }

  async function logout() {
    try {
      await apiRequest("/auth/logout", {
        method: "POST"
      });
    } finally {
      setUser(null);
      setCsrfToken(null);
    }
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        signup,
        logout,
        loadProfile
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error(
      "useAuth must be used inside AuthProvider."
    );
  }

  return context;
}
