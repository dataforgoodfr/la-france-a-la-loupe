import {
  InputRoot,
  InputTextareaControl,
  type InputRootProps,
  type InputTextareaControlProps,
} from "./primitives";
import { splitRootProps } from "./utils";

export interface InputTextareaProps
  extends InputTextareaControlProps, Pick<InputRootProps, "label" | "helper" | "sentiment"> {
  "data-hover"?: boolean;
  "data-focus"?: boolean;
}

export function InputTextarea(props: InputTextareaProps) {
  const [rootProps, controlProps] = splitRootProps(props);

  return (
    <InputRoot {...rootProps}>
      <InputTextareaControl {...controlProps} />
    </InputRoot>
  );
}
