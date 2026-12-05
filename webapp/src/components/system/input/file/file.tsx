import { clsx } from "clsx";
import { useEffect, useRef, useState, type ChangeEvent } from "react";
import { InputRoot, useControl } from "../primitives";
import type { InputProps } from "../types";
import { assignRef, splitRootProps } from "../utils";
import styles from "./file.module.css";

export type InputFileVariant = "inline" | "area";

export interface InputFileProps extends Omit<InputProps, "value" | "defaultValue" | "placeholder"> {
  variant?: InputFileVariant;
}

type InputFileControlProps = Omit<InputFileProps, "label" | "helper" | "sentiment">;

function readFileNames(input: HTMLInputElement) {
  return Array.from(input.files ?? [], (file) => file.name);
}

function InputFileControl({
  id,
  variant,
  ref,
  onChange,
  "aria-describedby": describedBy,
  ...htmlProps
}: InputFileControlProps) {
  const { label, controlProps } = useControl(id, describedBy);
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [fileNames, setFileNames] = useState<string[]>([]);
  const empty = fileNames.length === 0;

  // The input owns the file list: re-read it on mount, when the browser may restore a file, and after a form reset
  useEffect(() => {
    const input = inputRef.current;
    if (!input) return;
    setFileNames(readFileNames(input));

    const form = input.form;
    // The reset event fires before the form clears its fields
    const handleReset = () => {
      setTimeout(() => setFileNames(readFileNames(input)));
    };
    form?.addEventListener("reset", handleReset);
    return () => form?.removeEventListener("reset", handleReset);
  }, []);

  function handleChange(event: ChangeEvent<HTMLInputElement>) {
    setFileNames(readFileNames(event.currentTarget));
    onChange?.(event);
  }

  return (
    <>
      <span className={styles.input_file_border} aria-hidden="true" />
      <input
        ref={(node) => {
          inputRef.current = node;
          assignRef(ref, node);
        }}
        {...controlProps}
        type="file"
        data-empty={empty || undefined}
        onChange={handleChange}
        className={styles.input_file_control}
        {...htmlProps}
      />
      <label htmlFor={controlProps.id} className={styles.input_file_content}>
        {variant === "area" && <span className={styles.input_file_icon} aria-hidden="true" />}
        <span className={styles.input_file_label}>{label}</span>
        <span className={styles.input_file_value}>{fileNames.join(", ")}</span>
      </label>
    </>
  );
}

export function InputFile({ variant = "inline", ...props }: InputFileProps) {
  const [rootProps, controlProps] = splitRootProps(props);
  const sentiment = rootProps.sentiment ?? "neutral";

  return (
    <InputRoot
      {...rootProps}
      className={clsx(
        styles.input_file,
        styles[`input_file_variant_${variant}`],
        styles[`input_file_sentiment_${sentiment}`],
        rootProps.className,
      )}
    >
      <InputFileControl variant={variant} {...controlProps} />
    </InputRoot>
  );
}
