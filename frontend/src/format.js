export const categories = [
  "Продукты",
  "Транспорт",
  "Дом",
  "Досуг",
  "Здоровье",
  "Другое",
];
export const money = (n) =>
  new Intl.NumberFormat("ru-RU", {
    style: "currency",
    currency: "RUB",
    minimumFractionDigits: n % 100 ? 2 : 0,
  }).format(n / 100);
export function cents(value) {
  const str = String(value).trim().replace(",", ".");
  if (!/^\d{1,9}(\.\d{1,2})?$/.test(str)) return 0;
  const [a, b = ""] = str.split(".");
  return Number(a) * 100 + Number(b.padEnd(2, "0"));
}
export const today = () => {
  const d = new Date();
  return new Date(+d - d.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 10);
};
