import { InputPassword } from "./password";
import { InputControl, InputRoot, InputSlot } from "./primitives";
import { InputText } from "./text";

export type { InputPasswordProps } from "./password";
export type { InputControlProps, InputRootProps, InputSentiment } from "./primitives";
export type { InputProps } from "./types";

export const InputPrimitive = {
  Root: InputRoot,
  Control: InputControl,
  Slot: InputSlot,
};

export const Input = {
  Text: InputText,
  Password: InputPassword,
};
