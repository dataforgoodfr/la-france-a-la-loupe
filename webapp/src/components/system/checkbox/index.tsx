import { clsx } from "clsx";
import type { InputHTMLAttributes } from "react";
import styles from "./checkbox.module.css";

export type CheckboxType = "checkbox" | "radio";

export interface CheckboxProps extends InputHTMLAttributes<HTMLInputElement> {
  type?: CheckboxType;
  label?: string;
  "data-hover"?: boolean;
  "data-focused"?: boolean;
}

export function Checkbox({ type = "checkbox", label, className, ...htmlProps }: CheckboxProps) {
  return (
    <label className={styles.checkbox_container} data-disabled={htmlProps.disabled}>
      <input
        type={type}
        className={clsx(styles.checkbox, styles[`checkbox_type_${type}`], className)}
        data-disabled={htmlProps.disabled}
        {...htmlProps}
      />
      {label && <span className={styles.checkbox_label}>{label}</span>}
    </label>
  );
}
