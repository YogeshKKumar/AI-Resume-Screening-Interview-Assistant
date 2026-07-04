import { create } from "zustand";
import { api } from "../services/api";
import type { User } from "../types";

interface AuthState {
  user?: User;
  login: (email: string, password: string) => Promise<void>;
  register: (full_name: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  loadMe: () => Promise<void>;
}

export const useAuth = create<AuthState>((set) => ({
  async login(email, password) {
    const { data } = await api.post("/auth/login", { email, password });
    localStorage.setItem("access_token", data.access_token);
    localStorage.setItem("refresh_token", data.refresh_token);
    set({ user: data.user });
  },
  async register(full_name, email, password) {
    const { data } = await api.post("/auth/register", { full_name, email, password, role: "admin" });
    localStorage.setItem("access_token", data.access_token);
    localStorage.setItem("refresh_token", data.refresh_token);
    set({ user: data.user });
  },
  logout() {
    localStorage.clear();
    set({ user: undefined });
  },
  async loadMe() {
    if (!localStorage.getItem("access_token")) return;
    const { data } = await api.get("/auth/me");
    set({ user: data });
  }
}));
