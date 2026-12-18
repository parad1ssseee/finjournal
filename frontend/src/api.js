import Ajv from "ajv";
import formats from "ajv-formats";
import schemas from "./generated";
const ajv = formats(new Ajv());
const validators = Object.fromEntries(
  Object.entries(schemas).map(([name, value]) => [name, ajv.compile(value)]),
);
export function validate(type, data) {
  if (!validators[type](data))
    throw Error("Формат ответа не совпал с контрактом. Обновите страницу.");
  return data;
}
let tokens = null,
  updating = null;
export const logged = () => !!tokens;
export function logout() {
  tokens = null;
}
const messages = {
  auth: "Проверьте логин и пароль.",
  invalid: "Проверьте данные формы.",
  "already-void": "Запись уже отменена.",
  duplicate: "Логин занят. Выберите другой.",
  rate: "Слишком много попыток. Подождите минуту.",
  missing: "Операция недоступна.",
  "key-reused": "Данные изменились. Повторите ввод.",
};
export async function api(
  path,
  type,
  method = "GET",
  body = null,
  key = "",
  retried = false,
) {
  const headers = { "Content-Type": "application/json" };
  const current = tokens;
  if (current) headers.Authorization = "Bearer " + current.access;
  if (key) headers["Idempotency-Key"] = key;
  let res, data;
  const controller = new AbortController(),
    timer = setTimeout(() => controller.abort(), 8000);
  try {
    res = await fetch("/api/v1/" + path, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });
    data = await res.json().catch(() => null);
  } catch (e) {
    throw Error(
      e.name === "AbortError"
        ? "Время ожидания истекло. Повторите запрос."
        : "Нет соединения. Проверьте сеть и повторите.",
    );
  } finally {
    clearTimeout(timer);
  }
  if (res.status === 401 && current && !retried && type !== "Tokens") {
    if (current === tokens) {
      updating ??= api(
        "sessions/refresh",
        "Tokens",
        "POST",
        { refresh: current.refresh },
        "",
        true,
      ).finally(() => {
        updating = null;
      });
      await updating;
    }
    return api(path, type, method, body, key, true);
  }
  if (!res.ok) {
    if (res.status === 401 && retried) logout();
    const code = data?.type?.split(":").pop();
    const id = data?.request_id || res.headers.get("X-Request-Id");
    throw Object.assign(
      Error(
        (messages[code] ||
          data?.title ||
          "Сервис временно недоступен. Повторите позже.") +
          (id ? " · Запрос " + id : ""),
      ),
      {
        fields: data?.fields || [],
        retryable: res.status >= 500 || res.status === 429,
      },
    );
  }
  const value = validate(type, data);
  if (type === "Tokens" && (!retried || current === tokens)) tokens = value;
  return value;
}
