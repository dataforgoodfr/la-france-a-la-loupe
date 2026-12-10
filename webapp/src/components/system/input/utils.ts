import type { Ref } from "react";
import type { InputRootProps } from "./primitives";

type RootPropName = "label" | "helper" | "sentiment" | "className" | "data-hover" | "data-focus";

export function splitRootProps<T extends Pick<InputRootProps, RootPropName>>(props: T) {
  const {
    label,
    helper,
    sentiment,
    className,
    "data-hover": dataHover,
    "data-focus": dataFocus,
    ...controlProps
  } = props;
  const rootProps = {
    label,
    helper,
    sentiment,
    className,
    "data-hover": dataHover,
    "data-focus": dataFocus,
  };
  return [rootProps, controlProps] as const;
}

export function assignRef<T>(ref: Ref<T> | undefined, node: T | null) {
  if (typeof ref === "function") {
    ref(node);
  } else if (ref) {
    ref.current = node;
  }
}
