import { create } from 'zustand'

export const useAppStore = create((set, get) => ({
  searchQuery: '',
  searchResults: [],
  isSearching: false,
  setSearch: (q) => set({ searchQuery: q }),
  setSearchResults: (r) => set({ searchResults: r }),
  setIsSearching: (v) => set({ isSearching: v }),
  clearSearch: () => set({ searchQuery: '', searchResults: [] }),
}))
