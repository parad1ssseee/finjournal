<script setup>
import { ref, computed } from "vue";
import { api, logged, logout } from "./api";
import { categories, cents, money, today } from "./format";
import Boundary from "./AsyncBoundary.vue";
const login = ref(""),
  password = ref(""),
  name = ref(""),
  register = ref(false);
const month = ref(today().slice(0, 7)),
  rows = ref([]),
  report = ref(null),
  total = ref(0),
  offset = ref(0);
const saving = ref(false),
  loading = ref(false),
  error = ref(""),
  loadError = ref(""),
  notice = ref("");
const dialog = ref(),
  mode = ref("expense"),
  day = ref(today()),
  amount = ref(""),
  category = ref(categories[0]),
  selected = ref(null);
const labels = {
  income: "Доход",
  expense: "Расход",
  budget: "Лимит",
  cancel: "Отмена операции",
};
const palette = [
  "#106054",
  "#ef9952",
  "#777dcd",
  "#468ab0",
  "#b85b7b",
  "#9c9161",
];
const pageSize = 6;
const entries = computed(() => report.value?.groups || []);
const ring = computed(() => {
  if (!report.value?.expense) return "#e8ede8";
  let n = 0;
  return (
    "conic-gradient(" +
    entries.value
      .map((x, i) => {
        const a = n;
        n += (100 * x.spent) / report.value.expense;
        return palette[i % 6] + " " + a + "% " + n + "%";
      })
      .join(",") +
    ")"
  );
});
const monthText = computed(() =>
  new Date(month.value + "-01T12:00:00")
    .toLocaleString("ru-RU", { month: "long", year: "numeric" })
    .replace(" г.", ""),
);
let requestId = "",
  signature = "",
  generation = 0;
function leave() {
  generation++;
  logout();
  name.value = "";
  report.value = null;
  rows.value = [];
  password.value = "";
  error.value = "";
  notice.value = "";
  login.value = "";
  offset.value = 0;
  month.value = today().slice(0, 7);
  dialog.value?.close();
}
async function run(fn) {
  if (saving.value) return;
  saving.value = true;
  error.value = "";
  notice.value = "";
  try {
    await fn();
  } catch (e) {
    if (!logged() && name.value) leave();
    error.value = e.message;
  } finally {
    saving.value = false;
  }
}
function sign(demo = false) {
  run(async () => {
    const credentials = demo
      ? {
          login: "study_" + crypto.randomUUID().slice(0, 8),
          password: crypto.randomUUID(),
        }
      : { login: login.value, password: password.value };
    await api(
      demo || register.value ? "users" : "sessions",
      "Tokens",
      "POST",
      credentials,
    );
    password.value = "";
    name.value = demo ? "Учебный пример" : login.value;
    if (demo) {
      month.value = "2026-03";
      for (const [kind, amount, category, d] of [
        ["income", 4500000, "Другое", "03"],
        ["expense", 640000, "Продукты", "12"],
        ["expense", 180000, "Транспорт", "19"],
      ]) {
        await api(
          "entries",
          "Entry",
          "POST",
          { kind, amount, category, day: "2026-03-" + d },
          crypto.randomUUID(),
        );
      }
      await api("limits", "Limit", "PUT", {
        month: month.value,
        category: "Продукты",
        amount: 800000,
      });
    }
    await load(true);
  });
}
async function load(reset = false) {
  const ticket = ++generation;
  if (reset) offset.value = 0;
  loading.value = true;
  loadError.value = "";
  try {
    const [r, h] = await Promise.all([
      api("reports?month=" + month.value, "Report"),
      api(
        "entries?month=" +
          month.value +
          "&limit=" +
          pageSize +
          "&offset=" +
          offset.value,
        "History",
      ),
    ]);
    if (ticket !== generation) return;
    report.value = r;
    total.value = h.total;
    rows.value = h.items;
  } catch (e) {
    if (!logged()) {
      leave();
      error.value = "Сеанс истёк. Войдите снова.";
    } else if (ticket === generation) loadError.value = e.message;
  } finally {
    if (ticket === generation || !name.value) loading.value = false;
  }
}
function move(delta) {
  const d = new Date(month.value + "-01T12:00:00Z");
  d.setUTCMonth(d.getUTCMonth() + delta);
  if (d.getUTCFullYear() < 1900 || d.getUTCFullYear() > 2099) return;
  month.value = d.toISOString().slice(0, 7);
  load(true);
}
function open(kind, row = null) {
  selected.value = row;
  mode.value = kind;
  amount.value = "";
  error.value = "";
  requestId = "";
  category.value = categories[0];
  day.value = today().startsWith(month.value) ? today() : month.value + "-01";
  dialog.value.showModal();
}
function submit() {
  run(async () => {
    const n = cents(amount.value);
    if (mode.value === "cancel")
      await api("entries/" + selected.value.id, "Entry", "DELETE");
    else {
      if (!n)
        throw Error(
          "Введите положительную сумму до 999 999 999,99 ₽ с точностью до копейки.",
        );
      if (mode.value === "budget")
        await api("limits", "Limit", "PUT", {
          month: month.value,
          category: category.value,
          amount: n,
        });
      else {
        const body = {
          kind: mode.value,
          amount: n,
          category: category.value,
          day: day.value,
        };
        if (!requestId || signature !== JSON.stringify(body)) {
          signature = JSON.stringify(body);
          requestId = crypto.randomUUID();
        }
        await api("entries", "Entry", "POST", body, requestId);
        month.value = day.value.slice(0, 7);
      }
    }
    dialog.value.close();
    notice.value = mode.value === "cancel" ? "Операция отменена" : "Сохранено";
    await load(true);
  });
}
</script>
<template>
  <header>
    <div class="wrap bar">
      <div class="logo"><b aria-hidden="true">◒</b> Сальдо</div>
      <div v-if="name" class="user">
        {{ name }} <button class="link" @click="leave">Выйти</button>
      </div>
      <span v-else>Личный журнал</span>
    </div>
  </header>
  <main class="wrap">
    <section v-if="!name" class="welcome">
      <div>
        <small>ЛИЧНЫЕ ФИНАНСЫ</small>
        <h1>Сколько осталось<br />за месяц?</h1>
        <p>
          Записывайте доходы и расходы, следите за лимитами и сравнивайте траты
          по категориям.
        </p>
        <div class="sample">
          <span>Март · пример расчёта</span><strong>+36 800 ₽</strong>
          <div class="meter"><i></i></div>
          <div class="spread">
            <span>Доходы 45 000 ₽</span><span>Расходы 8 200 ₽</span>
          </div>
        </div>
      </div>
      <form class="card auth" @submit.prevent="sign()">
        <h2>{{ register ? "Создать журнал" : "Вход в журнал" }}</h2>
        <label
          >Логин<input
            v-model.trim="login"
            required
            autocomplete="username"
            pattern="[a-z0-9_]{3,32}"
            title="От 3 до 32 строчных латинских букв, цифр или знаков _"
        /></label>
        <span class="hint"
          >3–32 символа, латиница в нижнем регистре, цифры и _</span
        >
        <label
          >Пароль<input
            type="password"
            required
            minlength="10"
            maxlength="128"
            v-model="password"
            :autocomplete="register ? 'new-password' : 'current-password'"
            placeholder="Минимум 10 символов"
        /></label>
        <p v-if="error" role="alert">{{ error }}</p>
        <button :disabled="saving">
          {{ register ? "Зарегистрироваться" : "Войти" }}
        </button>
        <button
          type="button"
          class="link"
          @click="
            register = !register;
            error = '';
          "
        >
          {{ register ? "Уже есть аккаунт" : "Создать аккаунт" }}
        </button>
        <button
          type="button"
          class="pale"
          :disabled="saving"
          @click="sign(true)"
        >
          Открыть учебный пример ↗
        </button>
        <span class="hint"
          >В примере используются вымышленные суммы. После выхода создаётся
          новый журнал.</span
        >
      </form>
    </section>
    <template v-else>
      <div class="bar title">
        <h1>Обзор месяца</h1>
        <div class="period">
          <button aria-label="Предыдущий месяц" @click="move(-1)">‹</button
          ><strong>{{ monthText }}</strong
          ><button aria-label="Следующий месяц" @click="move(1)">›</button>
        </div>
      </div>
      <div class="toolbar">
        <button @click="open('expense')">+ Расход</button
        ><button class="pale" @click="open('income')">+ Доход</button
        ><button class="outline" @click="open('budget')">Задать лимит</button>
      </div>
      <p role="status" v-if="notice">{{ notice }}</p>
      <Boundary :busy="loading" :error="loadError" @retry="load()">
        <template v-if="report">
          <section class="numbers" aria-label="Итоги">
            <div
              v-for="(label, key) in {
                net: 'Итог месяца',
                income: 'Доходы',
                expense: 'Расходы',
              }"
              :key="key"
              class="card"
            >
              <span>{{ label }}</span
              ><strong
                >{{ key === "net" && report.net > 0 ? "+" : ""
                }}{{ money(report[key]) }}</strong
              >
            </div>
          </section>
          <div class="grid">
            <section class="card">
              <div class="bar">
                <h2>Операции</h2>
                <span>{{ total }} за месяц</span>
              </div>
              <Boundary :empty="!total" @add="open('expense')">
                <article v-for="row in rows" :key="row.id" class="row">
                  <i
                    aria-hidden="true"
                    :class="{ gain: row.kind === 'income' }"
                    >{{ row.kind === "income" ? "↙" : "↗" }}</i
                  >
                  <div>
                    <b>{{ row.category }}</b
                    ><span
                      >{{ row.day.split("-").reverse().join(".") }} ·
                      {{ labels[row.kind] || row.kind }}</span
                    >
                  </div>
                  <strong
                    >{{ row.kind === "income" ? "+" : "−"
                    }}{{ money(row.amount) }}</strong
                  >
                  <button
                    class="link"
                    :aria-label="'Отменить ' + row.category + ' ' + row.day"
                    @click="open('cancel', row)"
                  >
                    Отменить
                  </button>
                </article>
                <div class="bar pager" v-if="total > pageSize">
                  <button
                    class="link"
                    :disabled="!offset"
                    @click="
                      offset -= pageSize;
                      load();
                    "
                  >
                    Назад</button
                  >{{ offset + 1 }}–{{ offset + rows.length
                  }}<button
                    class="link"
                    :disabled="offset + pageSize >= total"
                    @click="
                      offset += pageSize;
                      load();
                    "
                  >
                    Далее
                  </button>
                </div>
              </Boundary>
            </section>
            <section class="card">
              <h2>Структура расходов</h2>
              <div class="ring" :style="{ background: ring }">
                <div>{{ money(report.expense) }}</div>
              </div>
              <p v-if="!entries.length">
                Добавьте расход или задайте лимит для категории.
              </p>
              <div class="group" v-for="(g, i) in entries" :key="g.category">
                <div class="spread">
                  <span
                    ><i :style="{ background: palette[i % 6] }"></i
                    >{{ g.category }}</span
                  ><b>{{ money(g.spent) }}</b>
                </div>
                <span v-if="g.limit" :class="{ over: g.left < 0 }"
                  >{{ g.left < 0 ? "Перерасход" : "Осталось" }}
                  {{ money(Math.abs(g.left)) }} из {{ money(g.limit) }}</span
                >
              </div>
            </section>
          </div></template
        ></Boundary
      >
      <dialog
        ref="dialog"
        aria-labelledby="modal-title"
        @cancel="saving && $event.preventDefault()"
      >
        <form @submit.prevent="submit">
          <h2 id="modal-title">{{ labels[mode] }}</h2>
          <p v-if="mode === 'cancel'">
            {{ selected.category }} · {{ money(selected.amount) }}. Запись
            исчезнет из отчёта. Восстановить её через интерфейс нельзя.
          </p>
          <template v-else>
            <label
              >Сумма, ₽<input
                v-model="amount"
                inputmode="decimal"
                placeholder="0,00"
                required
                autofocus
                :aria-invalid="!!error"
            /></label>
            <label
              >Категория<select v-model="category">
                <option v-for="c in categories" :key="c">{{ c }}</option>
              </select></label
            >
            <label v-if="mode !== 'budget'"
              >Дата<input
                type="date"
                min="1900-01-01"
                max="2099-12-31"
                required
                v-model="day"
            /></label>
            <p v-else>
              За {{ monthText }}. Новый лимит заменит предыдущий.
            </p></template
          >
          <p v-if="error" role="alert">{{ error }}</p>
          <button :disabled="saving">
            {{ mode === "cancel" ? "Подтвердить отмену" : "Сохранить" }}</button
          ><button
            type="button"
            :disabled="saving"
            class="link"
            @click="dialog.close()"
          >
            Закрыть
          </button>
        </form>
      </dialog>
    </template>
  </main>
  <footer class="wrap">Сальдо · Учебный проект ИВТ-234 · Суммы в рублях</footer>
</template>
