import { InputPassword } from "./password";
import { InputControl, InputRoot, InputSlot, InputTextareaControl } from "./primitives";
import { InputText } from "./text";
import { InputTextarea } from "./textarea";

export type { InputPasswordProps } from "./password";
export type {
  InputControlProps,
  InputRootProps,
  InputSentiment,
  InputTextareaControlProps,
} from "./primitives";
export type { InputTextareaProps } from "./textarea";
export type { InputProps } from "./types";

export const InputPrimitive = {
  Root: InputRoot,
  Control: InputControl,
  TextareaControl: InputTextareaControl,
  Slot: InputSlot,
};

export const Input = {
  Text: InputText,
  Password: InputPassword,
  Textarea: InputTextarea,
};
