import {defineConfig} from '@playwright/test'
export default defineConfig({testDir:'./e2e',timeout:45000,use:{baseURL:process.env.TEST_ORIGIN||'http://localhost:5173',launchOptions:{executablePath:process.env.CHROMIUM_PATH}},workers:1})
