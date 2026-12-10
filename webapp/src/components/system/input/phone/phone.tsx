import { useRef, useState, type FocusEvent } from "react";
import { getCountry, type Country, type CountryCode } from "./countries";
import { InputCountrySelect } from "./country-select";
import { InputControl, InputRoot, InputSlot } from "../primitives";
import type { InputProps } from "../types";
import { assignRef, splitRootProps } from "../utils";

export interface InputPhoneProps extends InputProps {
  defaultCountry?: CountryCode;
  countryLabel?: string;
  onCountryChange?: (country: Country) => void;
}

function setNativeValue(input: HTMLInputElement, value: string) {
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")?.set?.call(input, value);
  input.dispatchEvent(new Event("input", { bubbles: true }));
}

export function InputPhone({
  defaultCountry = "FR",
  countryLabel = "Indicatif pays",
  onCountryChange,
  disabled,
  ref,
  onFocus,
  onBlur,
  ...props
}: InputPhoneProps) {
  const [rootProps, controlProps] = splitRootProps(props);
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [countryCode, setCountryCode] = useState<CountryCode>(defaultCountry);
  const country = getCountry(countryCode);

  function handleCountryChange(nextCode: CountryCode) {
    const nextCountry = getCountry(nextCode);
    const input = inputRef.current;
    if (input?.value) {
      const number = input.value.startsWith(country.dialCode)
        ? input.value.slice(country.dialCode.length).trimStart()
        : input.value;
      setNativeValue(input, `${nextCountry.dialCode} ${number}`);
    }
    setCountryCode(nextCode);
    onCountryChange?.(nextCountry);
  }

  function handleFocus(event: FocusEvent<HTMLInputElement>) {
    if (!event.currentTarget.value) {
      setNativeValue(event.currentTarget, `${country.dialCode} `);
    }
    onFocus?.(event);
  }

  function handleBlur(event: FocusEvent<HTMLInputElement>) {
    if (event.currentTarget.value.trim() === country.dialCode) {
      setNativeValue(event.currentTarget, "");
    }
    onBlur?.(event);
  }

  return (
    <InputRoot {...rootProps}>
      <InputSlot>
        <InputCountrySelect
          country={country}
          label={countryLabel}
          disabled={disabled}
          onChange={handleCountryChange}
        />
      </InputSlot>
      <InputControl
        ref={(node) => {
          inputRef.current = node;
          assignRef(ref, node);
        }}
        type="tel"
        autoComplete="tel"
        disabled={disabled}
        onFocus={handleFocus}
        onBlur={handleBlur}
        {...controlProps}
      />
    </InputRoot>
  );
}
