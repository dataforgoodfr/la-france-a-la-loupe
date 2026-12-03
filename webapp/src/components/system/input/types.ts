import type { InputControlProps, InputRootProps } from "./primitives";

export interface InputProps
  extends Omit<InputControlProps, "type">, Pick<InputRootProps, "label" | "helper" | "sentiment"> {
  "data-hover"?: boolean;
  "data-focus"?: boolean;
}
