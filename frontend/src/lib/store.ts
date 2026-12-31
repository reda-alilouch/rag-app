import { createStore } from "redux";

const reducer = (state = { x: false }, action) => {
  return action.type === "CHANGE_X"
    ? { ...state, x: true }
    : state;
};

export const StoreShowMoreOptions = createStore(reducer)