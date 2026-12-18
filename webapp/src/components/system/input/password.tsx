import { InputControl, InputRoot } from "./primitives";
import type { InputProps } from "./types";
import { splitRootProps } from "./utils";

export type InputPasswordProps = InputProps;

export function InputPassword(props: InputPasswordProps) {
  const [rootProps, controlProps] = splitRootProps(props);

  return (
    <InputRoot {...rootProps}>
      <InputControl type="password" {...controlProps} />
    </InputRoot>
  );
}
