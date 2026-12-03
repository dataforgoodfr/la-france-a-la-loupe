import { InputControl, InputRoot } from "./primitives";
import type { InputProps } from "./types";
import { splitRootProps } from "./utils";

export function InputText(props: InputProps) {
  const [rootProps, controlProps] = splitRootProps(props);

  return (
    <InputRoot {...rootProps}>
      <InputControl type="text" {...controlProps} />
    </InputRoot>
  );
}
