<script setup>
defineProps({
  busy: Boolean,
  error: { type: String, default: "" },
  empty: Boolean,
});
defineEmits(["retry", "add"]);
</script>
<template>
  <p role="status" v-if="busy">Загружаем данные…</p>
  <div v-else-if="error" role="alert">
    {{ error }} <button class="link" @click="$emit('retry')">Повторить</button>
  </div>
  <div class="empty" v-else-if="empty">
    В этом месяце пока нет записей.
    <button class="link" @click="$emit('add')">Добавить первую</button>
  </div>
  <slot v-else />
</template>
