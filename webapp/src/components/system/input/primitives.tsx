import { clsx } from "clsx";
import {
  createContext,
  useContext,
  useId,
  type ComponentProps,
  type HTMLAttributes,
  type ReactNode,
} from "react";
import styles from "./input.module.css";

export type InputSentiment = "neutral" | "success" | "error";

interface InputContextValue {
  id: string;
  label: ReactNode;
  helperId?: string;
  sentiment: InputSentiment;
}

const InputContext = createContext<InputContextValue | null>(null);

export interface InputRootProps extends HTMLAttributes<HTMLDivElement> {
  label: ReactNode;
  helper?: ReactNode;
  sentiment?: InputSentiment;

  "data-hover"?: boolean;
  "data-focus"?: boolean;
}

export function InputRoot({
  label,
  helper,
  sentiment = "neutral",
  className,
  children,
  ...htmlProps
}: InputRootProps) {
  const id = useId();
  const helperId = helper ? `${id}-helper` : undefined;

  return (
    <InputContext value={{ id, label, helperId, sentiment }}>
      <div
        className={clsx(styles.input, styles[`input_sentiment_${sentiment}`], className)}
        {...htmlProps}
      >
        <div className={styles.input_field}>{children}</div>
        {helper && (
          <p id={helperId} className={styles.input_helper}>
            {helper}
          </p>
        )}
      </div>
    </InputContext>
  );
}

export function useControl(id: string | undefined, describedBy: string | undefined) {
  const context = useContext(InputContext);
  if (!context) {
    throw new Error("InputPrimitive.Control must be used inside InputPrimitive.Root");
  }

  return {
    label: context.label,
    controlProps: {
      id: id ?? context.id,
      "aria-invalid": context.sentiment === "error" || undefined,
      "aria-describedby": clsx(context.helperId, describedBy) || undefined,
    },
  };
}

export type InputControlProps = Omit<ComponentProps<"input">, "children">;

export function InputControl({
  id,
  placeholder = " ",
  className,
  "aria-describedby": describedBy,
  ...htmlProps
}: InputControlProps) {
  const { label, controlProps } = useControl(id, describedBy);

  return (
    <div className={styles.input_content}>
      <input
        {...controlProps}
        placeholder={placeholder}
        className={clsx(styles.input_control, className)}
        {...htmlProps}
      />
      <label htmlFor={controlProps.id} className={styles.input_label}>
        {label}
      </label>
    </div>
  );
}

export type InputTextareaControlProps = Omit<ComponentProps<"textarea">, "children">;

export function InputTextareaControl({
  id,
  placeholder = " ",
  rows = 3,
  className,
  "aria-describedby": describedBy,
  ...htmlProps
}: InputTextareaControlProps) {
  const { label, controlProps } = useControl(id, describedBy);

  return (
    <div className={styles.input_content}>
      <textarea
        {...controlProps}
        placeholder={placeholder}
        rows={rows}
        className={clsx(styles.input_control, styles.input_control_multiline, className)}
        {...htmlProps}
      />
      <label htmlFor={controlProps.id} className={styles.input_label}>
        {label}
      </label>
    </div>
  );
}

export function InputSlot({ className, children, ...htmlProps }: HTMLAttributes<HTMLSpanElement>) {
  return (
    <span className={clsx(styles.input_slot, className)} {...htmlProps}>
      {children}
    </span>
  );
}
