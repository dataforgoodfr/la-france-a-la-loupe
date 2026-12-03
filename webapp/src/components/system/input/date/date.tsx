import { useEffect, useRef, useState, type ChangeEvent, type FocusEvent } from "react";
import { InputControl, InputRoot, InputSlot } from "../primitives";
import type { InputProps } from "../types";
import { assignRef, splitRootProps } from "../utils";
import styles from "./date.module.css";

export interface InputDateProps extends InputProps {
  pickerLabel?: string;
}

function isEmpty(input: HTMLInputElement) {
  return input.value === "" && !input.validity.badInput;
}

export function InputDate({
  pickerLabel = "Ouvrir le calendrier",
  value,
  disabled,
  ref,
  onChange,
  onBlur,
  ...props
}: InputDateProps) {
  const [rootProps, controlProps] = splitRootProps(props);
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [empty, setEmpty] = useState(false);

  useEffect(() => {
    setEmpty(inputRef.current !== null && isEmpty(inputRef.current));
  }, [value]);

  function handleChange(event: ChangeEvent<HTMLInputElement>) {
    setEmpty(isEmpty(event.currentTarget));
    onChange?.(event);
  }

  function handleBlur(event: FocusEvent<HTMLInputElement>) {
    setEmpty(isEmpty(event.currentTarget));
    onBlur?.(event);
  }

  return (
    <InputRoot {...rootProps}>
      <InputControl
        ref={(node) => {
          inputRef.current = node;
          assignRef(ref, node);
        }}
        type="date"
        value={value}
        disabled={disabled}
        data-empty={empty || undefined}
        onChange={handleChange}
        onBlur={handleBlur}
        {...controlProps}
        className={styles.input_date_control}
      />
      <InputSlot>
        <button
          type="button"
          tabIndex={-1}
          aria-label={pickerLabel}
          disabled={disabled}
          onClick={() => {
            inputRef.current?.focus();
            inputRef.current?.showPicker();
          }}
          className={styles.input_date_picker}
        />
      </InputSlot>
    </InputRoot>
  );
}
