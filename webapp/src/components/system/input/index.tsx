import { InputDate } from "./date/date";
import { InputFile } from "./file/file";
import { InputPassword } from "./password";
import { InputPhone } from "./phone/phone";
import { InputControl, InputRoot, InputSlot, InputTextareaControl } from "./primitives";
import { InputText } from "./text";
import { InputTextarea } from "./textarea";

export type { InputDateProps } from "./date/date";
export type { InputFileProps, InputFileVariant } from "./file/file";
export type { InputPasswordProps } from "./password";
export type { Country, CountryCode } from "./phone/countries";
export type { InputPhoneProps } from "./phone/phone";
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
  Date: InputDate,
  Phone: InputPhone,
  Textarea: InputTextarea,
  File: InputFile,
};
