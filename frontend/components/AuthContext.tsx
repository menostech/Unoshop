"use client";

import { createContext, useCallback, useContext } from "react";
import useSWR, { type KeyedMutator } from "swr";

export type User = {
  id: string;
  email: string;
  role: string;
};

type AuthContextValue = {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

const fetcher = async (url: string): Promise<User> => {
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error("Not authenticated");
  }
  return res.json();
};

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const {
    data: user,
    error,
    isLoading,
    mutate,
  } = useSWR<User | null>("/api/auth/me", fetcher, {
    shouldRetryOnError: false,
  });

  const postAuth = useCallback(
    async (url: string, email: string, password: string, mutate: KeyedMutator<User | null>) => {
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      if (!res.ok) {
        let detail = "Request failed";
        try {
          const data = await res.json();
          if (typeof data.detail === "string") detail = data.detail;
        } catch {
          // non-JSON error body; keep generic message
        }
        throw new Error(detail);
      }
      const { user } = await res.json();
      await mutate(user as User, false);
    },
    []
  );

  const login = useCallback(
    (email: string, password: string) => postAuth("/api/auth/login", email, password, mutate as KeyedMutator<User | null>),
    [postAuth, mutate]
  );

  const register = useCallback(
    (email: string, password: string) => postAuth("/api/auth/register", email, password, mutate as KeyedMutator<User | null>),
    [postAuth, mutate]
  );

  const logout = useCallback(async () => {
    await fetch("/api/auth/logout", { method: "POST" });
    await mutate(null, false);
  }, [mutate]);

  return (
    <AuthContext.Provider
      value={{ user: error ? null : (user ?? null), loading: isLoading, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (ctx === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
