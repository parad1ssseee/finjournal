import {defineConfig} from '@playwright/test'
export default defineConfig({testDir:'tests/e2e',workers:1,timeout:30000,use:{baseURL:process.env.WEB_URL||'http://127.0.0.1:8000',channel:process.env.BROWSER_CHANNEL||undefined}})
