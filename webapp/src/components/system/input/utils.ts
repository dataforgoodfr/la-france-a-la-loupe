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
