import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { cartApi } from "../lib/api";
import type { Cart } from "../types";

interface CartContextValue {
  cart: Cart | null;
  loading: boolean;
  refresh: () => Promise<void>;
  add: (variantId: number, quantity?: number) => Promise<void>;
  update: (itemId: number, quantity: number) => Promise<void>;
  remove: (itemId: number) => Promise<void>;
}

const CartContext = createContext<CartContextValue | null>(null);

export function CartProvider({ children }: { children: React.ReactNode }) {
  const [cart, setCart] = useState<Cart | null>(null);
  const [loading, setLoading] = useState(true);
  const refresh = useCallback(async () => {
    try { setCart(await cartApi.get()); } finally { setLoading(false); }
  }, []);
  useEffect(() => { void refresh(); }, [refresh]);
  const value = useMemo<CartContextValue>(() => ({
    cart,
    loading,
    refresh,
    add: async (variantId, quantity = 1) => setCart(await cartApi.add(variantId, quantity)),
    update: async (itemId, quantity) => setCart(await cartApi.update(itemId, quantity)),
    remove: async (itemId) => setCart(await cartApi.remove(itemId)),
  }), [cart, loading, refresh]);
  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

// eslint-disable-next-line react-refresh/only-export-components
export function useCart() {
  const context = useContext(CartContext);
  if (!context) throw new Error("CartProvider 내부에서 사용해야 합니다.");
  return context;
}
