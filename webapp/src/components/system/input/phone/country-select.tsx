import { countries, toFlagEmoji, type Country, type CountryCode } from "./countries";
import styles from "./phone.module.css";

export interface InputCountrySelectProps {
  country: Country;
  label: string;
  disabled?: boolean;
  onChange: (code: CountryCode) => void;
}

export function InputCountrySelect({
  country,
  label,
  disabled,
  onChange,
}: InputCountrySelectProps) {
  return (
    <span className={styles.input_country}>
      <span className={styles.input_country_flag} aria-hidden="true">
        {toFlagEmoji(country.code)}
      </span>
      <span className={styles.input_country_chevron} aria-hidden="true" />
      <select
        aria-label={label}
        value={country.code}
        disabled={disabled}
        onChange={(event) => onChange(event.target.value as CountryCode)}
        className={styles.input_country_select}
      >
        {countries.map((option) => (
          <option key={option.code} value={option.code}>
            {`${toFlagEmoji(option.code)} ${option.name} (${option.dialCode})`}
          </option>
        ))}
      </select>
    </span>
  );
}
