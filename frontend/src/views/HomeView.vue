<script setup>
</script>

<template>
  <div class="home">
    <div class="home-inner">
      <p class="eyebrow">Ground station</p>
      <h1>Payload console</h1>
      <RouterLink to="/" class="btn btn-primary cta">Open console</RouterLink>
    </div>
  </div>
</template>

<style scoped>
.home {
  flex: 1;
  display: grid;
  place-items: center;
  padding: 2.5rem 1rem;
}

.home-inner {
  width: 100%;
  max-width: 420px;
}

.eyebrow {
  font-size: 0.78rem;
  color: var(--ink-faint);
  margin-bottom: 0.35rem;
}

h1 {
  font-size: 1.8rem;
  margin-bottom: 0.7rem;
}

.desc {
  font-size: 0.95rem;
  line-height: 1.55;
  color: var(--ink-soft);
  margin-bottom: 1.4rem;
}

.cta {
  text-decoration: none;
  display: inline-block;
}
</style>
