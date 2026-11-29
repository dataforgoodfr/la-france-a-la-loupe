import { clsx } from "clsx";
import type { InputHTMLAttributes } from "react";
import styles from "./checkbox.module.css";

export interface CheckboxProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  "data-hover"?: boolean;
  "data-focused"?: boolean;
}

export function Checkbox({ label, className, ...htmlProps }: CheckboxProps) {
  return (
    <label className={styles.checkbox_container}>
      <input
        type="checkbox"
        className={clsx(styles.checkbox, className)}
        data-disabled={htmlProps.disabled}
        {...htmlProps}
      />
      {label && <span className={styles.checkbox_label}>{label}</span>}
    </label>
  );
}
