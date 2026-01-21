/**
 * Zustand store for application state
 */

import { create } from 'zustand';

interface User {
  id: string;
  email: string;
  firstName: string;
  lastName: string;
  role: string;
}

interface AppState {
  user: User | null;
  token: string | null;
  tenantId: string | null;
  
  setUser: (user: User | null) => void;
  setToken: (token: string | null) => void;
  setTenantId: (tenantId: string | null) => void;
  logout: () => void;
}

export const useStore = create<AppState>((set) => ({
  user: null,
  token: null,
  tenantId: null,

  setUser: (user) => set({ user }),
  setToken: (token) => set({ token }),
  setTenantId: (tenantId) => set({ tenantId }),
  logout: () => set({ user: null, token: null, tenantId: null }),
}));
