"use client";

import { Provider } from "react-redux";
import { StoreShowMoreOptions } from "./store";

export default function StoreProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <Provider store={StoreShowMoreOptions}>
      {children}
    </Provider>
  );
}