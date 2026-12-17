export interface Country {
  code: string;
  name: string;
  dialCode: string;
}

export const countries = [
  { code: "FR", name: "France", dialCode: "+33" },
  { code: "GP", name: "Guadeloupe", dialCode: "+590" },
  { code: "GF", name: "Guyane", dialCode: "+594" },
  { code: "MQ", name: "Martinique", dialCode: "+596" },
  { code: "YT", name: "Mayotte", dialCode: "+262" },
  { code: "NC", name: "Nouvelle-Calédonie", dialCode: "+687" },
  { code: "PF", name: "Polynésie française", dialCode: "+689" },
  { code: "RE", name: "La Réunion", dialCode: "+262" },
  { code: "DE", name: "Allemagne", dialCode: "+49" },
  { code: "BE", name: "Belgique", dialCode: "+32" },
  { code: "ES", name: "Espagne", dialCode: "+34" },
  { code: "IT", name: "Italie", dialCode: "+39" },
  { code: "LU", name: "Luxembourg", dialCode: "+352" },
  { code: "MC", name: "Monaco", dialCode: "+377" },
  { code: "NL", name: "Pays-Bas", dialCode: "+31" },
  { code: "PT", name: "Portugal", dialCode: "+351" },
  { code: "GB", name: "Royaume-Uni", dialCode: "+44" },
  { code: "CH", name: "Suisse", dialCode: "+41" },
  { code: "DZ", name: "Algérie", dialCode: "+213" },
  { code: "MA", name: "Maroc", dialCode: "+212" },
  { code: "SN", name: "Sénégal", dialCode: "+221" },
  { code: "TN", name: "Tunisie", dialCode: "+216" },
  { code: "CA", name: "Canada", dialCode: "+1" },
  { code: "US", name: "États-Unis", dialCode: "+1" },
] as const satisfies readonly Country[];

export type CountryCode = (typeof countries)[number]["code"];

export function getCountry(code: CountryCode): Country {
  return countries.find((country) => country.code === code) ?? countries[0];
}

export function toFlagEmoji(code: string) {
  return String.fromCodePoint(...[...code].map((letter) => 0x1f1a5 + letter.charCodeAt(0)));
}
